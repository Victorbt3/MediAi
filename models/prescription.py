from app import db
from datetime import datetime
import json


class Prescription(db.Model):
    __tablename__ = 'prescriptions'

    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    patient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    _medicines = db.Column('medicines', db.Text, default='[]')
    diagnosis = db.Column(db.String(300))
    general_instructions = db.Column(db.Text)
    follow_up_date = db.Column(db.Date)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    doctor = db.relationship('User', foreign_keys=[doctor_id])
    patient = db.relationship('User', foreign_keys=[patient_id])

    @property
    def medicines(self):
        try:
            return json.loads(self._medicines)
        except Exception:
            return []

    @medicines.setter
    def medicines(self, value):
        self._medicines = json.dumps(value)

    def add_medicine(self, name, dosage, frequency, duration, instructions=''):
        meds = self.medicines
        meds.append({
            'name': name,
            'dosage': dosage,
            'frequency': frequency,
            'duration': duration,
            'instructions': instructions
        })
        self.medicines = meds

    def __repr__(self):
        return f'<Prescription {self.id} patient={self.patient_id}>'


class MedicalRecord(db.Model):
    __tablename__ = 'medical_records'

    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), nullable=False)
    patient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    symptoms = db.Column(db.Text)
    diagnosis = db.Column(db.String(300))
    vital_signs = db.Column(db.Text)  # JSON: bp, pulse, temp, etc.
    notes = db.Column(db.Text)
    lab_results = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    patient = db.relationship('User', foreign_keys=[patient_id])
    doctor = db.relationship('User', foreign_keys=[doctor_id])

    @property
    def vitals(self):
        try:
            return json.loads(self.vital_signs or '{}')
        except Exception:
            return {}

    @vitals.setter
    def vitals(self, value):
        self.vital_signs = json.dumps(value)

    def __repr__(self):
        return f'<MedicalRecord {self.id} patient={self.patient_id}>'
