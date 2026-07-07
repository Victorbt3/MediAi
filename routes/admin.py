from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from models.user import User, DoctorProfile, PatientProfile
from models.appointment import Appointment
from models.prescription import Prescription
from datetime import datetime, timedelta
from functools import wraps

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return login_required(decorated)


@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    total_users = User.query.count()
    total_patients = User.query.filter_by(role='patient').count()
    total_doctors = User.query.filter_by(role='doctor').count()
    total_appointments = Appointment.query.count()
    total_prescriptions = Prescription.query.count()
    completed_appointments = Appointment.query.filter_by(status='completed').count()
    pending_appointments = Appointment.query.filter_by(status='pending').count()

    # Appointment counts for last 7 days (for chart)
    labels, data = [], []
    for i in range(6, -1, -1):
        day = datetime.utcnow().date() - timedelta(days=i)
        count = Appointment.query.filter(
            db.func.date(Appointment.created_at) == day
        ).count()
        labels.append(day.strftime('%b %d'))
        data.append(count)

    # Specialization breakdown
    spec_data = db.session.query(
        DoctorProfile.specialization,
        db.func.count(DoctorProfile.id)
    ).group_by(DoctorProfile.specialization).all()

    recent_users = User.query.order_by(User.created_at.desc()).limit(10).all()
    doctors = User.query.filter_by(role='doctor').all()

    return render_template('admin/dashboard.html',
                           total_users=total_users,
                           total_patients=total_patients,
                           total_doctors=total_doctors,
                           total_appointments=total_appointments,
                           total_prescriptions=total_prescriptions,
                           completed_appointments=completed_appointments,
                           pending_appointments=pending_appointments,
                           chart_labels=labels,
                           chart_data=data,
                           spec_data=spec_data,
                           recent_users=recent_users,
                           doctors=doctors)
