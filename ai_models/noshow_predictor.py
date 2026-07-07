"""
No-Show Prediction AI
Uses GradientBoostingClassifier to predict if a patient will attend their appointment.
"""
import numpy as np
import os
import joblib
import random
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'saved', 'noshow_predictor.pkl')


def _generate_synthetic_data(n=2000):
    """Generate synthetic no-show prediction data."""
    random.seed(123)
    np.random.seed(123)
    X, y = [], []

    for _ in range(n):
        prev_attendance_rate = random.uniform(0.2, 1.0)   # historical show-up rate
        distance_km = random.uniform(0.5, 50.0)
        days_advance_booked = random.randint(0, 30)
        reminder_sent = random.randint(0, 1)
        appointment_type = random.randint(0, 3)  # general/follow-up/specialist/emergency
        age = random.randint(18, 80)
        num_prev_noshows = random.randint(0, 5)
        is_weekend = random.randint(0, 1)

        # Show-up probability logic
        show_prob = (
            0.4 * prev_attendance_rate
            - 0.01 * distance_km
            - 0.008 * days_advance_booked
            + 0.15 * reminder_sent
            + 0.05 * (appointment_type == 3)   # emergency = more likely to show
            - 0.05 * num_prev_noshows
            + 0.3  # base rate
        )
        show_prob = max(0.05, min(0.99, show_prob))
        will_attend = int(random.random() < show_prob)

        X.append([prev_attendance_rate, distance_km, days_advance_booked,
                  reminder_sent, appointment_type, age, num_prev_noshows, is_weekend])
        y.append(will_attend)

    return np.array(X), np.array(y)


def _train_model():
    X, y = _generate_synthetic_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = GradientBoostingClassifier(n_estimators=120, random_state=42, max_depth=4)
    model.fit(X_train, y_train)
    accuracy = model.score(X_test, y_test)

    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump({'model': model, 'accuracy': accuracy}, MODEL_PATH)
    return model, accuracy


def _load_or_train():
    if os.path.exists(MODEL_PATH):
        data = joblib.load(MODEL_PATH)
        return data['model'], data.get('accuracy', 0.82)
    return _train_model()


def predict_attendance(prev_attendance_rate=0.8, distance_km=5.0, days_advance_booked=3,
                       reminder_sent=1, appointment_type='general', age=30,
                       num_prev_noshows=0, is_weekend=0):
    """
    Predict attendance probability for a patient.

    Returns dict with:
    - attendance_probability: float 0-100
    - will_attend: bool
    - risk_level: 'Low' | 'Medium' | 'High'
    - risk_color: Bootstrap color class
    - recommendations: list of strings
    """
    model, accuracy = _load_or_train()

    type_map = {'general': 0, 'follow-up': 1, 'specialist': 2, 'emergency': 3}
    type_val = type_map.get(appointment_type, 0)

    features = np.array([[prev_attendance_rate, distance_km, days_advance_booked,
                          reminder_sent, type_val, age, num_prev_noshows, is_weekend]])

    proba = model.predict_proba(features)[0]
    attendance_prob = float(proba[1]) * 100  # probability of class 1 (will attend)

    if attendance_prob >= 75:
        risk_level = 'Low'
        risk_color = 'success'
    elif attendance_prob >= 50:
        risk_level = 'Medium'
        risk_color = 'warning'
    else:
        risk_level = 'High'
        risk_color = 'danger'

    recommendations = []
    if not reminder_sent:
        recommendations.append("Send appointment reminder via SMS/email")
    if distance_km > 20:
        recommendations.append("Offer telehealth alternative due to distance")
    if days_advance_booked > 14:
        recommendations.append("Re-confirm appointment 48 hours before")
    if num_prev_noshows > 2:
        recommendations.append("Consider overbooking policy for this patient")
    if not recommendations:
        recommendations.append("No special action required")

    return {
        'attendance_probability': round(attendance_prob, 1),
        'will_attend': attendance_prob >= 50,
        'risk_level': risk_level,
        'risk_color': risk_color,
        'recommendations': recommendations,
        'model_accuracy': round(accuracy * 100, 1)
    }
