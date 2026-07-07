from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from models.user import User, PatientProfile
from models.appointment import Appointment
from models.prescription import Prescription, MedicalRecord
from datetime import datetime
from functools import wraps
import json

doctor_bp = Blueprint('doctor', __name__)


def doctor_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'doctor':
            flash('Access restricted to doctors.', 'warning')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return login_required(decorated)


@doctor_bp.route('/dashboard')
@doctor_required
def dashboard():
    profile = current_user.doctor_profile
    today = datetime.utcnow().date()
    today_appointments = (Appointment.query
                          .filter_by(doctor_id=current_user.id)
                          .filter(db.func.date(Appointment.requested_date) == today)
                          .order_by(Appointment.requested_date).all())
    pending_count = (Appointment.query
                     .filter_by(doctor_id=current_user.id, status='pending').count())
    total_patients_count = (db.session.query(Appointment.patient_id)
                            .filter_by(doctor_id=current_user.id)
                            .distinct().count())
    total_appointments = Appointment.query.filter_by(doctor_id=current_user.id).count()
    total_prescriptions = Prescription.query.filter_by(doctor_id=current_user.id).count()

    # Recent patients
    recent_patient_ids = (db.session.query(Appointment.patient_id)
                          .filter_by(doctor_id=current_user.id)
                          .order_by(Appointment.created_at.desc())
                          .distinct().limit(5).all())
    recent_patients = [User.query.get(pid[0]) for pid in recent_patient_ids]

    return render_template('doctor/dashboard.html',
                           profile=profile,
                           today_appointments=today_appointments,
                           pending_count=pending_count,
                           total_patients=total_patients_count,
                           total_appointments=total_appointments,
                           total_prescriptions=total_prescriptions,
                           recent_patients=recent_patients)


@doctor_bp.route('/appointments')
@doctor_required
def appointments():
    status_filter = request.args.get('status', 'all')
    query = Appointment.query.filter_by(doctor_id=current_user.id)
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    all_appointments = query.order_by(Appointment.created_at.desc()).all()
    return render_template('doctor/appointments.html',
                           appointments=all_appointments,
                           current_filter=status_filter)


@doctor_bp.route('/appointments/<int:appt_id>/action', methods=['POST'])
@doctor_required
def appointment_action(appt_id):
    appt = Appointment.query.get_or_404(appt_id)
    if appt.doctor_id != current_user.id:
        flash('Unauthorized action.', 'danger')
        return redirect(url_for('doctor.appointments'))

    action = request.form.get('action')
    if action == 'confirm':
        appt.status = 'confirmed'
        appt.confirmed_date = appt.requested_date
        flash('Appointment confirmed.', 'success')
    elif action == 'reject':
        appt.status = 'rejected'
        appt.doctor_notes = request.form.get('notes', '')
        flash('Appointment rejected.', 'warning')
    elif action == 'complete':
        appt.status = 'completed'
        flash('Appointment marked as completed.', 'success')

    db.session.commit()
    return redirect(url_for('doctor.appointments'))


@doctor_bp.route('/patients')
@doctor_required
def patients():
    patient_ids = (db.session.query(Appointment.patient_id)
                   .filter_by(doctor_id=current_user.id)
                   .distinct().all())
    patient_list = [User.query.get(pid[0]) for pid in patient_ids if User.query.get(pid[0])]
    return render_template('doctor/patients.html', patients=patient_list)


@doctor_bp.route('/patients/<int:patient_id>')
@doctor_required
def patient_detail(patient_id):
    patient = User.query.get_or_404(patient_id)
    appointments = (Appointment.query
                    .filter_by(doctor_id=current_user.id, patient_id=patient_id)
                    .order_by(Appointment.requested_date.desc()).all())
    records = MedicalRecord.query.filter_by(patient_id=patient_id).order_by(MedicalRecord.created_at.desc()).all()
    prescriptions = Prescription.query.filter_by(patient_id=patient_id).order_by(Prescription.created_at.desc()).all()
    return render_template('doctor/patient_detail.html',
                           patient=patient,
                           appointments=appointments,
                           records=records,
                           prescriptions=prescriptions)


@doctor_bp.route('/prescribe/<int:appt_id>', methods=['GET', 'POST'])
@doctor_required
def create_prescription(appt_id):
    appt = Appointment.query.get_or_404(appt_id)
    if appt.doctor_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('doctor.appointments'))

    if request.method == 'POST':
        prescription = Prescription(
            appointment_id=appt_id,
            doctor_id=current_user.id,
            patient_id=appt.patient_id,
            diagnosis=request.form.get('diagnosis', ''),
            general_instructions=request.form.get('general_instructions', '')
        )

        # Parse medicines from form
        med_names = request.form.getlist('med_name[]')
        med_dosages = request.form.getlist('med_dosage[]')
        med_frequencies = request.form.getlist('med_frequency[]')
        med_durations = request.form.getlist('med_duration[]')
        med_instructions = request.form.getlist('med_instructions[]')

        meds = []
        for i, name in enumerate(med_names):
            if name.strip():
                meds.append({
                    'name': name.strip(),
                    'dosage': med_dosages[i] if i < len(med_dosages) else '',
                    'frequency': med_frequencies[i] if i < len(med_frequencies) else '',
                    'duration': med_durations[i] if i < len(med_durations) else '',
                    'instructions': med_instructions[i] if i < len(med_instructions) else ''
                })
        prescription.medicines = meds

        # Create medical record
        record = MedicalRecord(
            appointment_id=appt_id,
            patient_id=appt.patient_id,
            doctor_id=current_user.id,
            symptoms=request.form.get('symptoms', ''),
            diagnosis=request.form.get('diagnosis', ''),
            notes=request.form.get('notes', '')
        )

        appt.status = 'completed'
        db.session.add(prescription)
        db.session.add(record)
        db.session.commit()

        flash('Prescription created successfully!', 'success')
        return redirect(url_for('doctor.appointments'))

    return render_template('doctor/create_prescription.html', appointment=appt)


@doctor_bp.route('/analytics')
@doctor_required
def analytics():
    total_appointments = Appointment.query.filter_by(doctor_id=current_user.id).count()
    completed = Appointment.query.filter_by(doctor_id=current_user.id, status='completed').count()
    pending = Appointment.query.filter_by(doctor_id=current_user.id, status='pending').count()
    cancelled = Appointment.query.filter_by(doctor_id=current_user.id, status='cancelled').count() + \
                Appointment.query.filter_by(doctor_id=current_user.id, status='rejected').count()
    total_prescriptions = Prescription.query.filter_by(doctor_id=current_user.id).count()
    total_patients = (db.session.query(Appointment.patient_id)
                      .filter_by(doctor_id=current_user.id).distinct().count())

    return render_template('doctor/analytics.html',
                           total_appointments=total_appointments,
                           completed=completed,
                           pending=pending,
                           cancelled=cancelled,
                           total_prescriptions=total_prescriptions,
                           total_patients=total_patients)
