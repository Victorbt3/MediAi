"""
Health Risk Assessment AI
Uses Logistic Regression + Random Forest to predict health risks.
"""
import numpy as np
import os
import joblib
import random
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'saved', 'health_risk.pkl')

RISK_CONDITIONS = ['hypertension', 'diabetes', 'cardiac', 'obesity']


def _generate_synthetic_data(n=3000):
    """Generate synthetic health risk data."""
    random.seed(456)
    np.random.seed(456)
    X, y = [], []

    for _ in range(n):
        age = random.randint(18, 80)
        bmi = random.uniform(16.0, 45.0)
        systolic_bp = random.randint(90, 180)
        diastolic_bp = random.randint(60, 120)
        fasting_glucose = random.uniform(70, 280)
        smoker = random.randint(0, 1)
        physical_activity = random.randint(0, 3)  # 0=none,1=light,2=moderate,3=high
        family_history = random.randint(0, 1)
        stress_level = random.randint(1, 5)
        alcohol = random.randint(0, 2)  # 0=none,1=moderate,2=heavy

        # Hypertension risk
        hyp_risk = (
            (systolic_bp > 130) * 0.5
            + (diastolic_bp > 85) * 0.3
            + (age > 50) * 0.2
            + smoker * 0.15
            + family_history * 0.1
            + (stress_level > 3) * 0.1
        )
        hyp = int(hyp_risk > 0.5)

        # Diabetes risk
        diab_risk = (
            (bmi > 30) * 0.4
            + (fasting_glucose > 126) * 0.5
            + family_history * 0.15
            + (physical_activity == 0) * 0.15
            + (age > 45) * 0.1
        )
        diab = int(diab_risk > 0.5)

        # Cardiac risk
        card_risk = (
            smoker * 0.3
            + (systolic_bp > 140) * 0.3
            + (bmi > 30) * 0.2
            + (age > 55) * 0.2
            + (alcohol > 1) * 0.15
            + family_history * 0.15
        )
        card = int(card_risk > 0.5)

        # Obesity
        obese = int(bmi > 30)

        X.append([age, bmi, systolic_bp, diastolic_bp, fasting_glucose,
                  smoker, physical_activity, family_history, stress_level, alcohol])
        y.append([hyp, diab, card, obese])

    return np.array(X), np.array(y)


def _train_model():
    X, y = _generate_synthetic_data()
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    models = {}
    accuracies = {}
    for i, condition in enumerate(RISK_CONDITIONS):
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y[:, i], test_size=0.2, random_state=42
        )
        rf = RandomForestClassifier(n_estimators=80, random_state=42)
        rf.fit(X_train, y_train)
        accuracies[condition] = rf.score(X_test, y_test)
        models[condition] = rf

    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump({'models': models, 'scaler': scaler, 'accuracies': accuracies}, MODEL_PATH)
    return models, scaler, accuracies


def _load_or_train():
    if os.path.exists(MODEL_PATH):
        data = joblib.load(MODEL_PATH)
        return data['models'], data['scaler'], data.get('accuracies', {})
    return _train_model()


def assess_health_risk(age=30, weight_kg=70, height_cm=170,
                       systolic_bp=120, diastolic_bp=80,
                       fasting_glucose=95, smoker=False,
                       physical_activity='moderate', family_history=False,
                       stress_level=2, alcohol='none'):
    """
    Assess patient health risks.

    Returns dict with per-condition risk levels and overall summary.
    """
    models, scaler, accuracies = _load_or_train()

    bmi = weight_kg / ((height_cm / 100) ** 2) if height_cm > 0 else 25.0
    activity_map = {'none': 0, 'light': 1, 'moderate': 2, 'high': 3}
    alcohol_map = {'none': 0, 'moderate': 1, 'heavy': 2}

    features = np.array([[
        age, bmi, systolic_bp, diastolic_bp, fasting_glucose,
        int(smoker), activity_map.get(physical_activity, 2),
        int(family_history), stress_level, alcohol_map.get(alcohol, 0)
    ]])
    features_scaled = scaler.transform(features)

    results = {}
    for condition in RISK_CONDITIONS:
        model = models[condition]
        proba = model.predict_proba(features_scaled)[0]
        risk_prob = float(proba[1]) * 100

        if risk_prob >= 65:
            level = 'High'
            color = 'danger'
            icon = 'fa-exclamation-triangle'
        elif risk_prob >= 35:
            level = 'Medium'
            color = 'warning'
            icon = 'fa-exclamation-circle'
        else:
            level = 'Low'
            color = 'success'
            icon = 'fa-check-circle'

        results[condition] = {
            'probability': round(risk_prob, 1),
            'level': level,
            'color': color,
            'icon': icon,
            'label': condition.replace('_', ' ').title()
        }

    # Overall risk score
    avg_prob = np.mean([r['probability'] for r in results.values()])
    bmi_category = (
        'Underweight' if bmi < 18.5 else
        'Normal' if bmi < 25 else
        'Overweight' if bmi < 30 else
        'Obese'
    )

    return {
        'risks': results,
        'bmi': round(bmi, 1),
        'bmi_category': bmi_category,
        'overall_risk_score': round(avg_prob, 1),
        'model_accuracies': {k: round(v * 100, 1) for k, v in accuracies.items()}
    }
