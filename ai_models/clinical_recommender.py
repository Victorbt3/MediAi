"""
AI Clinical Recommender
Maps symptom phrases to recommended diagnoses, medications, and follow-ups, with allergy cross-matching checks.
"""
import re

# Alternatives for flagged medications
MED_ALTERNATIVES = {
    'Amoxicillin 500mg': {
        'name': 'Azithromycin 500mg',
        'dosage': '500mg',
        'frequency': 'Once daily (OD)',
        'duration': '3 Days',
        'instructions': 'Take 1 hour before or 2 hours after meals'
    },
    'Ibuprofen 400mg': {
        'name': 'Paracetamol 500mg',
        'dosage': '500mg',
        'frequency': 'Three times daily (TD)',
        'duration': '5 Days',
        'instructions': 'Take for pain or fever, do not exceed 4g/day'
    },
    'Aspirin 81mg': {
        'name': 'Clopidogrel 75mg',
        'dosage': '75mg',
        'frequency': 'Once daily (OD)',
        'duration': '30 Days',
        'instructions': 'Take with or without food'
    }
}

CLINICAL_MAP = [
    {
        'keywords': [r'chest\s*pain', r'shortness\s*of\s*breath', r'bp', r'pressure', r'hypertension'],
        'diagnosis': 'Hypertension Stage 2 / Angina Risk Evaluation',
        'urgency': 'high',
        'follow_up': '3 Days (Urgent follow-up)',
        'medications': [
            {
                'name': 'Lisinopril 10mg',
                'dosage': '10mg',
                'frequency': 'Once daily (OD)',
                'duration': '30 Days',
                'instructions': 'Take in the morning'
            },
            {
                'name': 'Amlodipine 5mg',
                'dosage': '5mg',
                'frequency': 'Once daily (OD)',
                'duration': '30 Days',
                'instructions': 'Take at bedtime'
            }
        ]
    },
    {
        'keywords': [r'headache', r'migraine', r'dizzy', r'dizziness', r'vision'],
        'diagnosis': 'Migraine Headaches / Tension Headache Syndrome',
        'urgency': 'medium',
        'follow_up': '14 Days',
        'medications': [
            {
                'name': 'Sumatriptan 50mg',
                'dosage': '50mg',
                'frequency': 'As needed (PRN)',
                'duration': '10 Days',
                'instructions': 'Take at the onset of migraine'
            },
            {
                'name': 'Ibuprofen 400mg',
                'dosage': '400mg',
                'frequency': 'Twice daily (BD)',
                'duration': '5 Days',
                'instructions': 'Take with food'
            }
        ]
    },
    {
        'keywords': [r'rash', r'skin', r'itch', r'itching', r'dermatitis', r'redness'],
        'diagnosis': 'Allergic Contact Dermatitis / Acute Urticaria',
        'urgency': 'low',
        'follow_up': '7 Days',
        'medications': [
            {
                'name': 'Hydrocortisone 1% Cream',
                'dosage': '1 Tube',
                'frequency': 'Twice daily (BD)',
                'duration': '7 Days',
                'instructions': 'Apply thinly to affected areas'
            },
            {
                'name': 'Loratadine 10mg',
                'dosage': '10mg',
                'frequency': 'Once daily (OD)',
                'duration': '14 Days',
                'instructions': 'Take in the evening'
            }
        ]
    },
    {
        'keywords': [r'cough', r'fever', r'throat', r'runny\s*nose', r'flu', r'congestion'],
        'diagnosis': 'Viral Upper Respiratory Infection (URI) / Tonsillitis',
        'urgency': 'low',
        'follow_up': '7 Days',
        'medications': [
            {
                'name': 'Amoxicillin 500mg',
                'dosage': '500mg',
                'frequency': 'Three times daily (TD)',
                'duration': '7 Days',
                'instructions': 'Take until finished'
            },
            {
                'name': 'Ibuprofen 400mg',
                'dosage': '400mg',
                'frequency': 'Three times daily (TD)',
                'duration': '5 Days',
                'instructions': 'Take with food for pain or fever'
            }
        ]
    },
    {
        'keywords': [r'joint', r'knee', r'swelling', r'stiff', r'back\s*pain', r'bone'],
        'diagnosis': 'Osteoarthritis / Musculoskeletal Back Strain',
        'urgency': 'low',
        'follow_up': '30 Days',
        'medications': [
            {
                'name': 'Naproxen 500mg',
                'dosage': '500mg',
                'frequency': 'Twice daily (BD)',
                'duration': '14 Days',
                'instructions': 'Take after meals'
            },
            {
                'name': 'Ibuprofen 400mg',
                'dosage': '400mg',
                'frequency': 'Three times daily (TD)',
                'duration': '7 Days',
                'instructions': 'Take as needed for pain with food'
            }
        ]
    },
    {
        'keywords': [r'diabetes', r'sugar', r'glucose', r'insulin', r'polyuria'],
        'diagnosis': 'Type 2 Diabetes Mellitus Management',
        'urgency': 'medium',
        'follow_up': '30 Days',
        'medications': [
            {
                'name': 'Metformin 500mg',
                'dosage': '500mg',
                'frequency': 'Twice daily (BD)',
                'duration': '30 Days',
                'instructions': 'Take with breakfast and dinner'
            }
        ]
    }
]

def recommend_treatment(symptoms, allergies_str=None):
    """
    Recommend primary diagnosis, medications, follow-up timelines, and allergy warning flags.
    """
    if not symptoms:
        return {
            'diagnosis': 'General Medical Consultation',
            'urgency': 'low',
            'follow_up': '30 Days',
            'medications': [],
            'warnings': []
        }

    symptoms_lower = symptoms.lower()
    matched_entry = None

    # Find the best matching clinical entry based on keywords
    for entry in CLINICAL_MAP:
        for kw in entry['keywords']:
            if re.search(kw, symptoms_lower):
                matched_entry = entry
                break
        if matched_entry:
            break

    # Fallback to general consultation if no match
    if not matched_entry:
        return {
            'diagnosis': 'Nonspecific Symptomatology (Requires evaluation)',
            'urgency': 'low',
            'follow_up': '14 Days',
            'medications': [],
            'warnings': ["No exact clinical matches found. Recommending manual clinical review."]
        }

    recommended_meds = []
    warnings = []
    allergies_lower = (allergies_str or '').lower().strip()

    for med in matched_entry['medications']:
        med_name = med['name']
        med_name_lower = med_name.lower()
        is_conflicting = False

        if allergies_lower:
            # Penicillin check
            if 'penicillin' in allergies_lower and any(kw in med_name_lower for kw in ['amoxicillin', 'penicillin', 'ampicillin']):
                is_conflicting = True
                conflict_cause = "Penicillin Allergy"
            # Aspirin check
            elif 'aspirin' in allergies_lower and 'aspirin' in med_name_lower:
                is_conflicting = True
                conflict_cause = "Aspirin Allergy"
            # NSAID check (e.g. Ibuprofen, Naproxen)
            elif any(x in allergies_lower for x in ['nsaid', 'ibuprofen', 'naproxen', 'aspirin']) and any(x in med_name_lower for x in ['ibuprofen', 'naproxen', 'aspirin']):
                is_conflicting = True
                conflict_cause = "NSAID Sensitivity"

        if is_conflicting:
            warnings.append(f"ALLERGY WARNING: Suggested medication '{med_name}' conflicts with patient's '{conflict_cause}'.")
            # Suggest alternative if exists, else flag med
            if med_name in MED_ALTERNATIVES:
                alt = MED_ALTERNATIVES[med_name].copy()
                alt['allergy_flagged'] = True
                alt['original_drug'] = med_name
                alt['instructions'] += f" [Allergy Alternative for {med_name}]"
                recommended_meds.append(alt)
            else:
                flagged_med = med.copy()
                flagged_med['allergy_flagged'] = True
                flagged_med['allergy_blocked'] = True
                recommended_meds.append(flagged_med)
        else:
            recommended_meds.append(med)

    return {
        'diagnosis': matched_entry['diagnosis'],
        'urgency': matched_entry['urgency'],
        'follow_up': matched_entry['follow_up'],
        'medications': recommended_meds,
        'warnings': warnings
    }
