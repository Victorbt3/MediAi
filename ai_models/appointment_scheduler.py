"""
Appointment Scheduling AI
Uses RandomForestClassifier to recommend optimal appointment time slots.
"""
import numpy as np
import os
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import random

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'saved', 'appointment_scheduler.pkl')

TIME_SLOTS = [
    '08:00 AM', '08:30 AM', '09:00 AM', '09:30 AM',
    '10:00 AM', '10:30 AM', '11:00 AM', '11:30 AM',
    '02:00 PM', '02:30 PM', '03:00 PM', '03:30 PM',
    '04:00 PM', '04:30 PM', '05:00 PM'
]

DAY_NAMES = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']


def _generate_synthetic_data(n=1500):
    """Generate synthetic appointment scheduling data."""
    random.seed(42)
    np.random.seed(42)
    X, y = [], []

    for _ in range(n):
        doctor_load = random.randint(0, 10)           # appointments already that day
        urgency = random.randint(0, 3)                # 0=low,1=normal,2=high,3=emergency
        appt_type = random.randint(0, 3)              # general/follow-up/specialist/emergency
        day_of_week = random.randint(0, 4)            # Mon-Fri
        patient_preference_morning = random.randint(0, 1)
        doctor_available_slots = random.randint(1, 15)
        wait_days = random.randint(0, 14)

        # Logic: low load mornings get early slots, high urgency gets earlier slots
        if urgency >= 2 or appt_type == 3:
            slot_idx = random.randint(0, 5)   # morning emergency slots
        elif patient_preference_morning and doctor_load < 5:
            slot_idx = random.randint(0, 7)
        elif doctor_load > 7:
            slot_idx = random.randint(8, 14)  # afternoon when morning is full
        else:
            slot_idx = random.randint(2, 11)

        slot_idx = min(slot_idx, len(TIME_SLOTS) - 1)
        X.append([doctor_load, urgency, appt_type, day_of_week,
                  patient_preference_morning, doctor_available_slots, wait_days])
        y.append(slot_idx)

    return np.array(X), np.array(y)


def _train_model():
    """Train the RandomForest scheduling model."""
    X, y = _generate_synthetic_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=8)
    model.fit(X_train, y_train)
    accuracy = model.score(X_test, y_test)

    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump({'model': model, 'accuracy': accuracy}, MODEL_PATH)
    return model, accuracy


def _load_or_train():
    """Load saved model or train a new one."""
    if os.path.exists(MODEL_PATH):
        data = joblib.load(MODEL_PATH)
        return data['model'], data.get('accuracy', 0.85)
    return _train_model()


def recommend_appointment(doctor_load=3, urgency='normal', appointment_type='general',
                          day_of_week=1, patient_preference_morning=1,
                          doctor_available_slots=8, wait_days=2):
    """
    Recommend an appointment time slot.

    Returns dict with:
    - recommended_day: e.g. 'Tuesday'
    - recommended_time: e.g. '10:30 AM'
    - reason: human-readable explanation
    - confidence: float 0-1
    """
    model, accuracy = _load_or_train()

    urgency_map = {'low': 0, 'normal': 1, 'high': 2, 'emergency': 3}
    type_map = {'general': 0, 'follow-up': 1, 'specialist': 2, 'emergency': 3}

    urgency_val = urgency_map.get(urgency, 1)
    type_val = type_map.get(appointment_type, 0)

    features = np.array([[doctor_load, urgency_val, type_val, day_of_week,
                          patient_preference_morning, doctor_available_slots, wait_days]])

    slot_idx = int(model.predict(features)[0])
    slot_idx = min(slot_idx, len(TIME_SLOTS) - 1)
    probas = model.predict_proba(features)[0]
    confidence = float(probas[slot_idx])

    recommended_day = DAY_NAMES[min(day_of_week, 4)]
    recommended_time = TIME_SLOTS[slot_idx]

    # Generate human-readable reason
    reasons = []
    if doctor_load <= 4:
        reasons.append("doctor availability is high")
    if doctor_available_slots >= 6:
        reasons.append("waiting time is low")
    if urgency_val >= 2:
        reasons.append("urgency level prioritizes early scheduling")
    if patient_preference_morning and slot_idx <= 7:
        reasons.append("patient morning preference is matched")
    if wait_days <= 3:
        reasons.append("appointment can be scheduled within 3 days")

    if not reasons:
        reasons = ["optimal slot based on historical booking patterns"]

    reason = f"Recommendation generated because {', and '.join(reasons)}."

    return {
        'recommended_day': recommended_day,
        'recommended_time': recommended_time,
        'recommended_slot': f"{recommended_day} {recommended_time}",
        'reason': reason,
        'confidence': round(confidence * 100, 1),
        'model_accuracy': round(accuracy * 100, 1)
    }
