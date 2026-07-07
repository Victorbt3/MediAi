from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from ai_models.appointment_scheduler import recommend_appointment
from ai_models.noshow_predictor import predict_attendance
from ai_models.health_risk import assess_health_risk
from ai_models.clinical_recommender import recommend_treatment

ai_bp = Blueprint('ai', __name__)


@ai_bp.route('/recommend-appointment', methods=['POST'])
@login_required
def recommend_appointment_api():
    data = request.get_json() or {}
    result = recommend_appointment(
        doctor_load=data.get('doctor_load', 3),
        urgency=data.get('urgency', 'normal'),
        appointment_type=data.get('appointment_type', 'general'),
        day_of_week=data.get('day_of_week', 1),
        patient_preference_morning=data.get('patient_preference_morning', 1),
        doctor_available_slots=data.get('doctor_available_slots', 8),
        wait_days=data.get('wait_days', 2)
    )
    return jsonify(result)


@ai_bp.route('/predict-noshow', methods=['POST'])
@login_required
def predict_noshow_api():
    data = request.get_json() or {}
    result = predict_attendance(
        prev_attendance_rate=data.get('prev_attendance_rate', 0.8),
        distance_km=data.get('distance_km', 5.0),
        days_advance_booked=data.get('days_advance_booked', 3),
        reminder_sent=data.get('reminder_sent', 1),
        appointment_type=data.get('appointment_type', 'general'),
        age=data.get('age', 35),
        num_prev_noshows=data.get('num_prev_noshows', 0)
    )
    return jsonify(result)


@ai_bp.route('/health-risk', methods=['POST'])
@login_required
def health_risk_api():
    data = request.get_json() or {}
    result = assess_health_risk(
        age=data.get('age', 30),
        weight_kg=data.get('weight_kg', 70),
        height_cm=data.get('height_cm', 170),
        systolic_bp=data.get('systolic_bp', 120),
        diastolic_bp=data.get('diastolic_bp', 80),
        fasting_glucose=data.get('fasting_glucose', 95),
        smoker=data.get('smoker', False),
        physical_activity=data.get('physical_activity', 'moderate'),
        family_history=data.get('family_history', False),
        stress_level=data.get('stress_level', 2),
        alcohol=data.get('alcohol', 'none')
    )
    return jsonify(result)


@ai_bp.route('/recommend-treatment', methods=['POST'])
@login_required
def recommend_treatment_api():
    data = request.get_json() or {}
    symptoms = data.get('symptoms', '')
    patient_id = data.get('patient_id')

    allergies = None
    if patient_id:
        from models.user import User
        patient = User.query.get(patient_id)
        if patient and patient.patient_profile:
            allergies = patient.patient_profile.allergies

    result = recommend_treatment(symptoms, allergies)
    return jsonify(result)
