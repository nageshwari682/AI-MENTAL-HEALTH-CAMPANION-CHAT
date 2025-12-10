"""
Backend Data Service - 100% Free Database for Medical & Mental Health Information
No API keys, credits, or subscriptions needed
"""

# Complete Medical Database
MEDICAL_DATABASE = {
    'conditions': {
        'chest_pain': {
            'name': 'Chest Pain',
            'severity': 'high',
            'emergency': True,
            'description': 'Chest pain can indicate a serious condition like heart disease',
            'symptoms': ['Pressure in chest', 'Sharp pain', 'Burning sensation', 'Shortness of breath'],
            'causes': ['Heart disease', 'Anxiety', 'Muscle strain', 'Acid reflux'],
            'first_aid': ['Call 911', 'Stop activity', 'Sit down', 'Chew aspirin if available'],
            'prevention': ['Regular exercise', 'Healthy diet', 'Stress management', 'Regular checkups']
        },
        'fever': {
            'name': 'Fever',
            'severity': 'moderate',
            'emergency': False,
            'description': 'Fever is body\'s response to infection',
            'symptoms': ['High temperature', 'Chills', 'Sweating', 'Body aches'],
            'causes': ['Infection', 'Inflammation', 'Heat exposure'],
            'first_aid': ['Rest', 'Hydrate', 'Cool compress', 'Pain reliever'],
            'prevention': ['Hand hygiene', 'Vaccinations', 'Healthy diet']
        },
        'headache': {
            'name': 'Headache',
            'severity': 'mild',
            'emergency': False,
            'description': 'Common pain in head region',
            'symptoms': ['Throbbing pain', 'Pressure', 'Tension'],
            'causes': ['Stress', 'Dehydration', 'Lack of sleep', 'Eye strain'],
            'first_aid': ['Rest', 'Hydration', 'Dark room', 'Pain relief'],
            'prevention': ['Sleep well', 'Manage stress', 'Stay hydrated']
        },
        'cold': {
            'name': 'Common Cold',
            'severity': 'mild',
            'emergency': False,
            'description': 'Viral respiratory infection',
            'symptoms': ['Runny nose', 'Cough', 'Sore throat', 'Sneezing'],
            'causes': ['Viral infection'],
            'first_aid': ['Rest', 'Fluids', 'Vitamin C', 'Throat lozenges'],
            'prevention': ['Hand washing', 'Avoid sick people', 'Clean surfaces']
        },
        'flu': {
            'name': 'Influenza',
            'severity': 'moderate',
            'emergency': False,
            'description': 'Contagious respiratory illness',
            'symptoms': ['Fever', 'Cough', 'Body aches', 'Fatigue'],
            'causes': ['Influenza virus'],
            'first_aid': ['Rest', 'Antiviral medication', 'Hydration', 'Pain relief'],
            'prevention': ['Flu vaccine', 'Hand hygiene', 'Avoid crowds']
        },
        'asthma': {
            'name': 'Asthma Attack',
            'severity': 'high',
            'emergency': True,
            'description': 'Airway inflammation causing breathing difficulty',
            'symptoms': ['Shortness of breath', 'Wheezing', 'Chest tightness', 'Coughing'],
            'causes': ['Allergens', 'Exercise', 'Cold air', 'Stress'],
            'first_aid': ['Use inhaler', 'Sit upright', 'Call 911 if severe', 'Stay calm'],
            'prevention': ['Avoid triggers', 'Use inhaler', 'Clean air', 'Regular exercise']
        },
        'anxiety': {
            'name': 'Anxiety Disorder',
            'severity': 'moderate',
            'emergency': False,
            'description': 'Excessive worry and fear',
            'symptoms': ['Racing heart', 'Sweating', 'Trembling', 'Panic'],
            'causes': ['Stress', 'Trauma', 'Medical conditions'],
            'first_aid': ['Breathing exercises', 'Grounding techniques', 'Meditation'],
            'prevention': ['Therapy', 'Exercise', 'Meditation', 'Sleep']
        },
    },
    'medications': {
        'paracetamol': {
            'name': 'Paracetamol (Acetaminophen)',
            'type': 'Pain reliever',
            'uses': ['Fever reduction', 'Pain relief', 'Cold symptoms'],
            'dosage': '500-1000mg every 4-6 hours',
            'side_effects': ['Liver damage if overused', 'Allergic reactions'],
            'precautions': ['Do not exceed 4000mg daily']
        },
        'ibuprofen': {
            'name': 'Ibuprofen',
            'type': 'Anti-inflammatory',
            'uses': ['Pain relief', 'Fever', 'Inflammation'],
            'dosage': '200-400mg every 4-6 hours',
            'side_effects': ['Stomach upset', 'Allergic reactions'],
            'precautions': ['Take with food', 'Avoid if ulcers']
        },
    },
    'first_aid_kit': [
        'Bandages', 'Gauze pads', 'Antibiotic ointment', 'Pain relievers',
        'Thermometer', 'Tweezers', 'Scissors', 'Elastic bandage',
        'Ice pack', 'Antihistamine', 'Antacid', 'Hydrocortisone cream'
    ]
}

# Complete Mental Health Database
MENTAL_HEALTH_DATABASE = {
    'conditions': {
        'depression': {
            'name': 'Major Depression',
            'severity': 'moderate',
            'emergency': False,
            'description': 'Persistent sad mood affecting daily functioning',
            'symptoms': ['Sadness', 'Loss of interest', 'Fatigue', 'Sleep changes'],
            'causes': ['Brain chemistry', 'Life events', 'Loss', 'Stress'],
            'treatment': ['Therapy', 'Medication', 'Lifestyle changes'],
            'hotlines': ['National Suicide Prevention: 988', 'Crisis Text Line: HOME to 741741']
        },
        'anxiety': {
            'name': 'Anxiety Disorder',
            'severity': 'moderate',
            'emergency': False,
            'description': 'Excessive worry and fear',
            'symptoms': ['Racing heart', 'Sweating', 'Panic', 'Tension'],
            'causes': ['Stress', 'Trauma', 'Caffeine', 'Medical conditions'],
            'treatment': ['CBT', 'Medication', 'Relaxation techniques', 'Exercise'],
            'hotlines': ['Anxiety Helpline: 1-800-950-NAMI']
        },
        'panic_disorder': {
            'name': 'Panic Disorder',
            'severity': 'moderate',
            'emergency': False,
            'description': 'Recurring panic attacks',
            'symptoms': ['Panic attacks', 'Fear of attacks', 'Avoidance', 'Hypervigilance'],
            'causes': ['Brain chemistry', 'Stress', 'Trauma'],
            'treatment': ['Therapy', 'Medication', 'Breathing exercises'],
            'hotlines': ['Panic Support: 1-800-950-NAMI']
        },
        'ptsd': {
            'name': 'PTSD',
            'severity': 'moderate',
            'emergency': False,
            'description': 'Trauma-related stress disorder',
            'symptoms': ['Flashbacks', 'Nightmares', 'Hypervigilance', 'Avoidance'],
            'causes': ['Trauma', 'Violence', 'Accidents'],
            'treatment': ['Trauma therapy', 'EMDR', 'Medication'],
            'hotlines': ['SAMHSA: 1-800-662-4357']
        },
        'bipolar': {
            'name': 'Bipolar Disorder',
            'severity': 'moderate',
            'emergency': False,
            'description': 'Extreme mood swings',
            'symptoms': ['Manic episodes', 'Depressive episodes', 'Risky behavior'],
            'causes': ['Brain chemistry', 'Genetics'],
            'treatment': ['Mood stabilizers', 'Therapy', 'Routine'],
            'hotlines': ['Bipolar Support Alliance: 1-800-273-8255']
        },
        'ocd': {
            'name': 'OCD',
            'severity': 'moderate',
            'emergency': False,
            'description': 'Obsessive-compulsive disorder',
            'symptoms': ['Intrusive thoughts', 'Compulsions', 'Anxiety'],
            'causes': ['Brain chemistry', 'Genetics', 'Stress'],
            'treatment': ['ERP therapy', 'Medication', 'CBT'],
            'hotlines': ['OCD Foundation: 1-800-950-NAMI']
        },
    },
    'coping_strategies': {
        'breathing': ['4-7-8 breathing', 'Box breathing', 'Deep breathing', 'Diaphragm breathing'],
        'exercise': ['Walking', 'Running', 'Yoga', 'Swimming', 'Cycling'],
        'mindfulness': ['Meditation', 'Mindful breathing', 'Body scan', 'Journaling'],
        'social': ['Talk to friend', 'Join group', 'Call helpline', 'Online support'],
        'self_care': ['Sleep', 'Healthy diet', 'Shower', 'Relaxation', 'Hobbies']
    },
    'resources': {
        'crisis_hotlines': {
            '988': 'National Suicide Prevention Lifeline',
            'Crisis Text': 'Text HOME to 741741',
            'SAMHSA': '1-800-662-4357'
        },
        'self_help': [
            'Meditation apps: Headspace, Calm',
            'Therapy: BetterHelp, Talkspace',
            'Support: NAMI, DBSA',
            'Books: Mind-body connection'
        ]
    }
}

# Health Tips Database
HEALTH_TIPS = {
    'nutrition': [
        'Eat colorful vegetables',
        'Drink 8 glasses of water daily',
        'Limit sugar intake',
        'Eat protein with each meal',
        'Include whole grains',
        'Healthy fats for brain health'
    ],
    'exercise': [
        '150 minutes moderate activity weekly',
        'Strength training 2x weekly',
        'Flexibility exercises',
        'Walk for 30 minutes daily',
        'Find activity you enjoy',
        'Exercise with others for motivation'
    ],
    'sleep': [
        'Sleep 7-9 hours nightly',
        'Consistent sleep schedule',
        'Dark, cool bedroom',
        'No screens before bed',
        'Relaxation before sleep',
        'Avoid caffeine after 3pm'
    ],
    'stress_management': [
        'Daily meditation',
        'Breathing exercises',
        'Time in nature',
        'Social connection',
        'Hobbies and interests',
        'Professional help when needed'
    ],
    'preventive_care': [
        'Annual checkups',
        'Vaccinations',
        'Cancer screening',
        'Blood pressure monitoring',
        'Dental care',
        'Eye exams'
    ]
}

def get_medical_condition(condition_name):
    """Get medical condition details"""
    return MEDICAL_DATABASE['conditions'].get(condition_name.lower())

def get_mental_health_condition(condition_name):
    """Get mental health condition details"""
    return MENTAL_HEALTH_DATABASE['conditions'].get(condition_name.lower())

def get_all_medical_conditions():
    """Get list of all medical conditions"""
    return list(MEDICAL_DATABASE['conditions'].keys())

def get_all_mental_health_conditions():
    """Get list of all mental health conditions"""
    return list(MENTAL_HEALTH_DATABASE['conditions'].keys())

def get_health_tips(category):
    """Get health tips by category"""
    return HEALTH_TIPS.get(category, [])

def get_all_categories():
    """Get all health tip categories"""
    return list(HEALTH_TIPS.keys())
