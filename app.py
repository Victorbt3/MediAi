from flask import Flask # type: ignore
from flask_sqlalchemy import SQLAlchemy # type: ignore
from flask_login import LoginManager # type: ignore
from config import Config
from datetime import datetime
import os

db = SQLAlchemy()
login_manager = LoginManager()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Ensure AI models save directory exists
    os.makedirs(app.config['AI_MODELS_DIR'], exist_ok=True)
    if os.environ.get('VERCEL') != '1':
        os.makedirs(os.path.join(os.path.dirname(__file__), 'database'), exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'

    # Inject `now` into every template context globally
    @app.context_processor
    def inject_now():
        return {'now': datetime.utcnow()}

    # Register blueprints
    from routes.auth import auth_bp
    from routes.patient import patient_bp
    from routes.doctor import doctor_bp
    from routes.admin import admin_bp
    from routes.appointments import appointments_bp
    from routes.prescriptions import prescriptions_bp
    from routes.ai_routes import ai_bp
    from routes.main import main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(patient_bp, url_prefix='/patient')
    app.register_blueprint(doctor_bp, url_prefix='/doctor')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(appointments_bp, url_prefix='/appointments')
    app.register_blueprint(prescriptions_bp, url_prefix='/prescriptions')
    app.register_blueprint(ai_bp, url_prefix='/ai')

    with app.app_context():
        from models import user, appointment, prescription
        db.create_all()
        # Seed demo data
        from database.seed import seed_database
        seed_database()

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
