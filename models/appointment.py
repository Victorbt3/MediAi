from app import db
from datetime import datetime


class Appointment(db.Model):
    __tablename__ = 'appointments'

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    requested_date = db.Column(db.DateTime, nullable=False)
    confirmed_date = db.Column(db.DateTime)
    ai_recommended_time = db.Column(db.String(100))
    ai_recommendation_reason = db.Column(db.Text)
    appointment_type = db.Column(db.String(50), default='general')  # general, follow-up, emergency, specialist
    urgency = db.Column(db.String(20), default='normal')  # low, normal, high, emergency
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, rejected, completed, cancelled
    noshow_probability = db.Column(db.Float)  # 0.0 - 1.0
    symptoms = db.Column(db.Text)
    notes = db.Column(db.Text)
    doctor_notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship to medical record
    medical_record = db.relationship('MedicalRecord', backref='appointment', uselist=False, cascade='all, delete-orphan')
    prescriptions = db.relationship('Prescription', backref='appointment', lazy='dynamic', cascade='all, delete-orphan')

    @property
    def status_badge_class(self):
        mapping = {
            'pending': 'warning',
            'confirmed': 'success',
            'rejected': 'danger',
            'completed': 'info',
            'cancelled': 'secondary'
        }
        return mapping.get(self.status, 'secondary')

    @property
    def urgency_badge_class(self):
        mapping = {
            'low': 'success',
            'normal': 'primary',
            'high': 'warning',
            'emergency': 'danger'
        }
        return mapping.get(self.urgency, 'secondary')

    @property
    def attendance_risk_label(self):
        if self.noshow_probability is None:
            return 'Unknown'
        prob = self.noshow_probability
        if prob >= 0.8:
            return 'High'
        elif prob >= 0.5:
            return 'Medium'
        else:
            return 'Low'

    def __repr__(self):
        return f'<Appointment {self.id} patient={self.patient_id} doctor={self.doctor_id} status={self.status}>'
