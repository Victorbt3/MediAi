from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from models.user import User, DoctorProfile, PatientProfile
from datetime import datetime

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password) and user.is_active_account:
            login_user(user, remember=remember)
            next_page = request.args.get('next')
            if user.role == 'doctor':
                return redirect(next_page or url_for('doctor.dashboard'))
            elif user.role == 'admin':
                return redirect(next_page or url_for('admin.dashboard'))
            else:
                return redirect(next_page or url_for('patient.dashboard'))
        flash('Invalid email or password. Please try again.', 'danger')

    return render_template('auth/login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        role = request.form.get('role', 'patient')
        phone = request.form.get('phone', '')

        if User.query.filter_by(email=email).first():
            flash('Email already registered. Please login instead.', 'warning')
            return redirect(url_for('auth.login'))

        user = User(name=name, email=email, role=role, phone=phone)
        user.set_password(password)
        db.session.add(user)
        db.session.flush()

        if role == 'doctor':
            specialization = request.form.get('specialization', 'General Medicine')
            experience = int(request.form.get('experience', 0))
            profile = DoctorProfile(
                user_id=user.id,
                specialization=specialization,
                experience_years=experience,
                bio=f"Experienced {specialization} specialist.",
                consultation_fee=75.0
            )
            db.session.add(profile)
        else:
            dob_str = request.form.get('dob')
            dob = None
            if dob_str:
                try:
                    dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
                except ValueError:
                    pass
            profile = PatientProfile(user_id=user.id, date_of_birth=dob)
            db.session.add(profile)

        db.session.commit()
        flash('Account created successfully! Please login.', 'success')
        return redirect(url_for('auth.login'))

    specializations = [
        'Cardiology', 'Dermatology', 'Endocrinology', 'Gastroenterology',
        'General Medicine', 'Neurology', 'Oncology', 'Orthopedics',
        'Pediatrics', 'Psychiatry', 'Pulmonology', 'Radiology', 'Urology'
    ]
    return render_template('auth/register.html', specializations=specializations)


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.index'))
