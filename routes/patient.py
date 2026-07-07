from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from models.user import User, PatientProfile
from models.appointment import Appointment
from models.prescription import Prescription, MedicalRecord
from datetime import datetime, timedelta
from functools import wraps

patient_bp = Blueprint('patient', __name__)


def patient_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'patient':
            flash('Access restricted to patients.', 'warning')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return login_required(decorated)


@patient_bp.route('/dashboard')
@patient_required
def dashboard():
    profile = current_user.patient_profile
    upcoming = (Appointment.query
                .filter_by(patient_id=current_user.id)
                .filter(Appointment.status.in_(['pending', 'confirmed']))
                .filter(Appointment.requested_date >= datetime.utcnow())
                .order_by(Appointment.requested_date)
                .limit(5).all())
    past = (Appointment.query
            .filter_by(patient_id=current_user.id, status='completed')
            .order_by(Appointment.requested_date.desc())
            .limit(5).all())
    prescriptions = (Prescription.query
                     .filter_by(patient_id=current_user.id, is_active=True)
                     .order_by(Prescription.created_at.desc())
                     .limit(3).all())
    total_appointments = Appointment.query.filter_by(patient_id=current_user.id).count()
    total_prescriptions = Prescription.query.filter_by(patient_id=current_user.id).count()
    return render_template('patient/dashboard.html',
                           profile=profile,
                           upcoming=upcoming,
                           past=past,
                           prescriptions=prescriptions,
                           total_appointments=total_appointments,
                           total_prescriptions=total_prescriptions)


@patient_bp.route('/appointments')
@patient_required
def appointments():
    all_appointments = (Appointment.query
                        .filter_by(patient_id=current_user.id)
                        .order_by(Appointment.created_at.desc()).all())
    doctors = (User.query.filter_by(role='doctor')
               .join(User.doctor_profile) # type: ignore
               .all())
    return render_template('patient/appointments.html',
                           appointments=all_appointments,
                           doctors=doctors)


@patient_bp.route('/prescriptions')
@patient_required
def prescriptions():
    all_prescriptions = (Prescription.query
                         .filter_by(patient_id=current_user.id)
                         .order_by(Prescription.created_at.desc()).all())
    return render_template('patient/prescriptions.html', prescriptions=all_prescriptions)


@patient_bp.route('/medical-history')
@patient_required
def medical_history():
    records = (MedicalRecord.query
               .filter_by(patient_id=current_user.id)
               .order_by(MedicalRecord.created_at.desc()).all())
    return render_template('patient/medical_history.html', records=records)


@patient_bp.route('/ai-health')
@patient_required
def ai_health():
    profile = current_user.patient_profile
    return render_template('patient/ai_insights.html', profile=profile)


@patient_bp.route('/profile', methods=['GET', 'POST'])
@patient_required
def profile():
    patient_profile = current_user.patient_profile
    if request.method == 'POST':
        current_user.name = request.form.get('name', current_user.name)
        current_user.phone = request.form.get('phone', current_user.phone)
        if patient_profile:
            patient_profile.blood_type = request.form.get('blood_type')
            patient_profile.allergies = request.form.get('allergies')
            patient_profile.chronic_conditions = request.form.get('chronic_conditions')
            patient_profile.emergency_contact_name = request.form.get('emergency_contact_name')
            patient_profile.emergency_contact_phone = request.form.get('emergency_contact_phone')
        db.session.commit()
        flash('Profile updated successfully!', 'success')
    return render_template('patient/dashboard.html',
                           profile=patient_profile,
                           upcoming=[], past=[], prescriptions=[],
                           total_appointments=0, total_prescriptions=0)
