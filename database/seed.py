"""
Database seeder - creates demo accounts and sample data.
"""
from datetime import datetime, timedelta, date
import random


def seed_database():
    from app import db
    from models.user import User, DoctorProfile, PatientProfile
    from models.appointment import Appointment
    from models.prescription import Prescription, MedicalRecord

    # Only seed if empty
    if User.query.count() > 0:
        return

    print("🌱 Seeding demo database...")

    # ── Admin ──────────────────────────────────────────────────────────────
    admin = User(name='Dr. Admin', email='admin@mediai.com', role='admin', phone='+1-555-0001')
    admin.set_password('password123')
    db.session.add(admin)

    # ── Doctors ────────────────────────────────────────────────────────────
    doctor_data = [
        ('Dr. Sarah Johnson', 'doctor@mediai.com', 'Cardiology', 12, 4.9, 150.0,
         'Board-certified cardiologist with 12 years experience in interventional cardiology.'),
        ('Dr. Michael Chen', 'mchen@mediai.com', 'Neurology', 8, 4.7, 130.0,
         'Specialist in neurological disorders, epilepsy, and stroke management.'),
        ('Dr. Emily Rodriguez', 'erodriguez@mediai.com', 'Pediatrics', 6, 4.8, 100.0,
         'Compassionate pediatrician dedicated to child health and development.'),
        ('Dr. James Wilson', 'jwilson@mediai.com', 'Orthopedics', 15, 4.6, 120.0,
         'Expert in joint replacement surgery and sports medicine.'),
        ('Dr. Aisha Patel', 'apatel@mediai.com', 'Dermatology', 9, 4.8, 110.0,
         'Dermatologist specializing in skin conditions and cosmetic procedures.'),
    ]

    doctors = []
    for name, email, spec, exp, rating, fee, bio in doctor_data:
        doc = User(name=name, email=email, role='doctor', phone=f'+1-555-{random.randint(1000,9999)}')
        doc.set_password('password123')
        db.session.add(doc)
        db.session.flush()
        profile = DoctorProfile(
            user_id=doc.id, specialization=spec, experience_years=exp,
            bio=bio, rating=rating, consultation_fee=fee,
            license_number=f'LIC-{random.randint(10000,99999)}',
            total_patients=random.randint(50, 400)
        )
        db.session.add(profile)
        doctors.append(doc)

    # ── Patients ───────────────────────────────────────────────────────────
    patient_data = [
        ('Alex Thompson', 'patient@mediai.com', date(1990, 5, 14), 'Male', 'A+', 78, 178, None),
        ('Maria Garcia', 'mgarcia@mediai.com', date(1985, 11, 23), 'Female', 'O-', 65, 165, 'Penicillin'),
        ('Robert Lee', 'rlee@mediai.com', date(1978, 3, 7), 'Male', 'B+', 85, 180, None),
        ('Jennifer Adams', 'jadams@mediai.com', date(1995, 8, 19), 'Female', 'AB+', 60, 162, 'Latex'),
        ('David Kim', 'dkim@mediai.com', date(1965, 12, 1), 'Male', 'O+', 90, 175, 'Aspirin'),
    ]

    patients = []
    for name, email, dob, gender, blood, weight, height, allergy in patient_data:
        pat = User(name=name, email=email, role='patient', phone=f'+1-555-{random.randint(1000,9999)}')
        pat.set_password('password123')
        db.session.add(pat)
        db.session.flush()
        profile = PatientProfile(
            user_id=pat.id, date_of_birth=dob, gender=gender,
            blood_type=blood, weight_kg=weight, height_cm=height,
            allergies=allergy,
            emergency_contact_name='Emergency Contact',
            emergency_contact_phone='+1-555-9999'
        )
        db.session.add(profile)
        patients.append(pat)

    db.session.flush()

    # ── Appointments ───────────────────────────────────────────────────────
    statuses = ['completed', 'completed', 'confirmed', 'pending', 'cancelled']
    types = ['general', 'follow-up', 'specialist', 'emergency']
    urgencies = ['low', 'normal', 'normal', 'high']
    symptoms_pool = [
        'Chest pain and shortness of breath',
        'Persistent headache and dizziness',
        'Skin rash and itching',
        'Joint pain and swelling',
        'Cough and fever',
        'Back pain',
        'Fatigue and weakness',
    ]
    ai_reasons_pool = [
        'doctor availability is high, and waiting time is low.',
        'urgency level prioritizes early scheduling, and optimal slot based on historical patterns.',
        'patient morning preference is matched, and doctor load is low.',
    ]

    appointments = []
    for i, patient in enumerate(patients):
        for j in range(random.randint(2, 5)):
            days_offset = random.randint(-60, 14)
            appt_date = datetime.utcnow() + timedelta(days=days_offset)
            doctor = doctors[random.randint(0, len(doctors) - 1)]
            appt_type = random.choice(types)
            urgency = random.choice(urgencies)
            status = random.choice(statuses)
            if days_offset > 0 and status == 'completed':
                status = 'confirmed'

            day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
            time_slots = ['09:00 AM', '10:30 AM', '11:00 AM', '02:00 PM', '03:30 PM']
            rec_day = random.choice(day_names)
            rec_time = random.choice(time_slots)

            appt = Appointment(
                patient_id=patient.id,
                doctor_id=doctor.id,
                requested_date=appt_date,
                appointment_type=appt_type,
                urgency=urgency,
                symptoms=random.choice(symptoms_pool),
                status=status,
                ai_recommended_time=f'{rec_day} {rec_time}',
                ai_recommendation_reason=f'Recommendation generated because {random.choice(ai_reasons_pool)}',
                noshow_probability=round(random.uniform(0.05, 0.4), 2),
                created_at=datetime.utcnow() - timedelta(days=abs(days_offset) + 1)
            )
            db.session.add(appt)
            db.session.flush()
            appointments.append(appt)

            # Add medical record and prescription for completed appointments
            if status == 'completed':
                diagnoses = ['Hypertension Stage 1', 'Tension Headache', 'Contact Dermatitis',
                             'Osteoarthritis', 'Viral Upper Respiratory Infection', 'Lumbar Strain']
                record = MedicalRecord(
                    appointment_id=appt.id,
                    patient_id=patient.id,
                    doctor_id=doctor.id,
                    symptoms=appt.symptoms,
                    diagnosis=random.choice(diagnoses),
                    notes='Patient responded well to treatment. Follow-up in 2 weeks.'
                )
                db.session.add(record)
                db.session.flush()

                medicines_pool = [
                    ('Amlodipine', '5mg', 'Once daily', '30 days', 'Take with or without food'),
                    ('Ibuprofen', '400mg', 'Three times daily', '7 days', 'Take with food'),
                    ('Loratadine', '10mg', 'Once daily', '14 days', 'Avoid alcohol'),
                    ('Metformin', '500mg', 'Twice daily', '30 days', 'Take with meals'),
                    ('Omeprazole', '20mg', 'Once daily', '14 days', 'Take 30 min before meals'),
                ]
                prescription = Prescription(
                    appointment_id=appt.id,
                    doctor_id=doctor.id,
                    patient_id=patient.id,
                    diagnosis=record.diagnosis,
                    general_instructions='Rest adequately, stay hydrated, and follow up as scheduled.'
                )
                selected_meds = random.sample(medicines_pool, random.randint(1, 3))
                prescription.medicines = [
                    {'name': m[0], 'dosage': m[1], 'frequency': m[2],
                     'duration': m[3], 'instructions': m[4]}
                    for m in selected_meds
                ]
                db.session.add(prescription)

    db.session.commit()
    print("✅ Database seeded with demo data!")
    print("   👤 Accounts: patient@mediai.com / doctor@mediai.com / admin@mediai.com")
    print("   🔑 Password: password123")
