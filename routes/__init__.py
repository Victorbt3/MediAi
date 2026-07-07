from routes.main import main_bp
from routes.auth import auth_bp
from routes.patient import patient_bp
from routes.doctor import doctor_bp
from routes.admin import admin_bp
from routes.appointments import appointments_bp
from routes.prescriptions import prescriptions_bp
from routes.ai_routes import ai_bp

__all__ = [
    'main_bp', 'auth_bp', 'patient_bp', 'doctor_bp',
    'admin_bp', 'appointments_bp', 'prescriptions_bp', 'ai_bp'
]
