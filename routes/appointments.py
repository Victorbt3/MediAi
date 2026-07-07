from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from models.user import User, DoctorProfile
from models.appointment import Appointment
from ai_models.appointment_scheduler import recommend_appointment
from ai_models.noshow_predictor import predict_attendance
from datetime import datetime, timedelta
import random

appointments_bp = Blueprint('appointments', __name__)


@appointments_bp.route('/book', methods=['POST'])
@login_required
def book():
    if current_user.role != 'patient':
        return jsonify({'error': 'Only patients can book appointments'}), 403

    doctor_id = int(request.form.get('doctor_id'))
    appointment_type = request.form.get('appointment_type', 'general')
    urgency = request.form.get('urgency', 'normal')
    symptoms = request.form.get('symptoms', '')
    requested_date_str = request.form.get('requested_date')

    try:
        requested_date = datetime.strptime(requested_date_str, '%Y-%m-%dT%H:%M')
    except (ValueError, TypeError):
        requested_date = datetime.utcnow() + timedelta(days=2)

    doctor = User.query.get_or_404(doctor_id)
    doctor_profile = doctor.doctor_profile

    # Run AI scheduling
    doctor_load = Appointment.query.filter_by(
        doctor_id=doctor_id,
        status='confirmed'
    ).filter(
        db.func.date(Appointment.requested_date) == requested_date.date()
    ).count()

    ai_rec = recommend_appointment(
        doctor_load=doctor_load,
        urgency=urgency,
        appointment_type=appointment_type,
        day_of_week=requested_date.weekday() % 5,
        doctor_available_slots=max(1, 15 - doctor_load)
    )

    # Run no-show prediction
    prev_appointments = Appointment.query.filter_by(patient_id=current_user.id).count()
    prev_completed = Appointment.query.filter_by(patient_id=current_user.id, status='completed').count()
    attendance_rate = (prev_completed / prev_appointments) if prev_appointments > 0 else 0.8
    days_advance = max(0, (requested_date.date() - datetime.utcnow().date()).days)

    noshow = predict_attendance(
        prev_attendance_rate=attendance_rate,
        distance_km=random.uniform(2, 20),
        days_advance_booked=days_advance,
        reminder_sent=1,
        appointment_type=appointment_type
    )

    appt = Appointment(
        patient_id=current_user.id,
        doctor_id=doctor_id,
        requested_date=requested_date,
        appointment_type=appointment_type,
        urgency=urgency,
        symptoms=symptoms,
        status='pending',
        ai_recommended_time=ai_rec['recommended_slot'],
        ai_recommendation_reason=ai_rec['reason'],
        noshow_probability=1.0 - (noshow['attendance_probability'] / 100)
    )
    db.session.add(appt)
    db.session.commit()

    flash(
        f'Appointment booked! AI recommends: <strong>{ai_rec["recommended_slot"]}</strong>. '
        f'Attendance probability: <strong>{noshow["attendance_probability"]}%</strong>.',
        'success'
    )
    return redirect(url_for('patient.appointments'))


@appointments_bp.route('/cancel/<int:appt_id>', methods=['POST'])
@login_required
def cancel(appt_id):
    appt = Appointment.query.get_or_404(appt_id)
    if appt.patient_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('patient.appointments'))
    if appt.status in ('completed', 'cancelled'):
        flash('Cannot cancel this appointment.', 'warning')
        return redirect(url_for('patient.appointments'))
    appt.status = 'cancelled'
    db.session.commit()
    flash('Appointment cancelled.', 'info')
    return redirect(url_for('patient.appointments'))
