"""
Free AI Service - 100% Free with NO API Keys, Credits, or Subscriptions
Uses local keyword matching for medical and mental health responses
Completely offline, no external API calls needed
"""

import json
import logging

logger = logging.getLogger(__name__)

# System prompts for different chat types
SYSTEM_PROMPTS = {
    'medical': (
        "You are a concise medical assistant. Evaluate symptom descriptions, determine urgency, "
        "and suggest first aid steps when appropriate. Be clear about when emergency services are needed. "
        "Keep responses brief and actionable. Always remind users: For life-threatening emergencies, CALL 911 IMMEDIATELY."
    ),
    'mental_health': (
        "You are a compassionate mental health assistant. Provide empathetic support, practical coping strategies, "
        "and mental health resources. Assess if the person is in crisis and suggest professional help when needed. "
        "Keep responses supportive and non-judgmental."
    )
}

# Medical symptom database - completely free, no API needed
MEDICAL_RESPONSES = {
    'chest pain': {
        'severity': 'high',
        'requires_911': True,
        'response': 'Chest pain is a serious symptom. CALL 911 IMMEDIATELY. While waiting: Stop activity, sit/lie down, try to relax. If available, chew an aspirin. Do not drive yourself.',
        'first_aid': ['Stop any physical activity', 'Sit or lie down', 'Call 911', 'Chew aspirin if available', 'Stay calm']
    },
    'heart attack': {
        'severity': 'high',
        'requires_911': True,
        'response': 'CALL 911 IMMEDIATELY. Heart attack symptoms include chest pain, shortness of breath, sweating, nausea. Chew aspirin while waiting. Do not delay.',
        'first_aid': ['Call 911 immediately', 'Chew aspirin', 'Loosen tight clothing', 'Sit or lie down', 'Monitor breathing']
    },
    'difficulty breathing': {
        'severity': 'high',
        'requires_911': True,
        'response': 'Difficulty breathing is urgent. CALL 911 IMMEDIATELY. Sit upright, try to breathe slowly and deeply. Avoid lying down.',
        'first_aid': ['Sit upright', 'Call 911', 'Loosen tight clothing', 'Breathe slowly', 'Stay calm']
    },
    'asthma attack': {
        'severity': 'high',
        'requires_911': True,
        'response': 'Asthma attack is a medical emergency. Use your inhaler. If symptoms worsen or you cannot speak, CALL 911. Sit upright and try to stay calm.',
        'first_aid': ['Use rescue inhaler', 'Sit upright', 'Call 911 if no improvement in 15 minutes', 'Loosen clothing', 'Slow breathing']
    },
    'severe bleeding': {
        'severity': 'high',
        'requires_911': True,
        'response': 'Severe bleeding requires immediate attention. CALL 911. Apply direct pressure with clean cloth. Keep wound elevated if possible.',
        'first_aid': ['Apply direct pressure', 'Call 911', 'Elevate wound', 'Use tourniquets if needed', 'Stay calm']
    },
    'loss of consciousness': {
        'severity': 'high',
        'requires_911': True,
        'response': 'Loss of consciousness is life-threatening. CALL 911 IMMEDIATELY. Place person in recovery position. Do not move if spine injury suspected.',
        'first_aid': ['Call 911', 'Place in recovery position', 'Monitor breathing', 'Keep airway clear', 'Do not move unnecessarily']
    },
    'choking': {
        'severity': 'high',
        'requires_911': True,
        'response': 'CALL 911 if choking persists. Try the Heimlich maneuver: Stand behind person, place hands above navel, push upward quickly. Repeat if necessary.',
        'first_aid': ['Try Heimlich maneuver', 'Call 911 if unsuccessful', 'Do not leave person alone', 'Monitor breathing', 'Try back blows']
    },
    'stroke': {
        'severity': 'high',
        'requires_911': True,
        'response': 'STROKE WARNING: Face drooping, arm weakness, speech difficulty - CALL 911 IMMEDIATELY. Time is critical. Note the time symptoms started.',
        'first_aid': ['Call 911 immediately', 'Note time of onset', 'Do not eat/drink', 'Keep person calm', 'Monitor vital signs']
    },
    'seizure': {
        'severity': 'high',
        'requires_911': True,
        'response': 'CALL 911. During seizure: Move person away from hazards, place on side, do not restrain. Stay with person until emergency arrives.',
        'first_aid': ['Move away from hazards', 'Place on side', 'Do not restrain', 'Time the seizure', 'Call 911 if first time']
    },
    'severe allergic reaction': {
        'severity': 'high',
        'requires_911': True,
        'response': 'Severe allergic reaction (anaphylaxis) is life-threatening. CALL 911. Use EpiPen if available. Lie down with legs elevated. Monitor breathing.',
        'first_aid': ['Use EpiPen if available', 'Call 911', 'Lie down with legs elevated', 'Monitor breathing', 'Second dose after 5-15 minutes if needed']
    },
    'poisoning': {
        'severity': 'high',
        'requires_911': True,
        'response': 'CALL 911 or Poison Control (1-800-222-1222). Do not induce vomiting. Have container of poison ready. Remain calm and provide information.',
        'first_aid': ['Call Poison Control or 911', 'Do not induce vomiting', 'Have poison container ready', 'Monitor vital signs', 'Stay with person']
    },
    'broken bone': {
        'severity': 'high',
        'requires_911': False,
        'response': 'For broken bones: Immobilize the area, apply ice, elevate if possible. Go to ER or call 911 if severe pain or deformity. Do not move unnecessarily.',
        'first_aid': ['Immobilize the area', 'Apply ice wrapped in cloth', 'Elevate if possible', 'Seek medical care', 'Do not move the injured part']
    },
    'deep wound': {
        'severity': 'high',
        'requires_911': False,
        'response': 'Deep wounds need medical care. Apply pressure, elevate, and keep clean. Get to ER if bleeding won\'t stop or edges don\'t meet.',
        'first_aid': ['Apply pressure', 'Elevate wound', 'Keep clean', 'Get medical care', 'Monitor for infection']
    },
    'fever': {
        'severity': 'moderate',
        'requires_911': False,
        'response': 'A fever is your body fighting infection. Rest, drink fluids, use fever-reducing medication if needed. Seek medical care if fever exceeds 103°F or lasts more than 3 days.',
        'first_aid': ['Rest', 'Drink fluids', 'Cool compress', 'Light clothing', 'Monitor temperature']
    },
    'high fever': {
        'severity': 'moderate',
        'requires_911': False,
        'response': 'High fever (above 103°F) needs medical attention. Use fever reducers, cold compresses, drink fluids. Call doctor if persists.',
        'first_aid': ['Use fever reducers', 'Cold compresses', 'Drink fluids', 'Light clothing', 'Call doctor']
    },
    'cough': {
        'severity': 'mild',
        'requires_911': False,
        'response': 'For a cough: Stay hydrated, use honey, lozenges, or cough medicine. Seek care if accompanied by blood, severe pain, or lasts over 2 weeks.',
        'first_aid': ['Stay hydrated', 'Use honey', 'Lozenges', 'Cough medicine', 'Rest']
    },
    'sore throat': {
        'severity': 'mild',
        'requires_911': False,
        'response': 'For sore throat: Gargle with salt water, drink warm liquids, use lozenges, take pain reliever. See doctor if fever or difficulty swallowing.',
        'first_aid': ['Gargle with salt water', 'Warm liquids', 'Lozenges', 'Pain reliever', 'Rest voice']
    },
    'headache': {
        'severity': 'mild',
        'requires_911': False,
        'response': 'For a headache: Rest in a quiet, dark room, drink water, take pain medication. Seek care if severe or accompanied by other symptoms.',
        'first_aid': ['Rest', 'Hydrate', 'Pain relief medication', 'Cool compress', 'Quiet environment']
    },
    'migraine': {
        'severity': 'moderate',
        'requires_911': False,
        'response': 'For migraines: Rest in dark room, apply ice/heat, take pain medication early. Avoid triggers. See doctor if frequent or severe.',
        'first_aid': ['Dark quiet room', 'Ice or heat', 'Pain medication', 'Avoid triggers', 'Relax']
    },
    'nausea': {
        'severity': 'mild',
        'requires_911': False,
        'response': 'For nausea: Sit down, sip water slowly, avoid strong smells. Ginger tea may help. Seek care if it persists or you cannot keep fluids down.',
        'first_aid': ['Sit down', 'Sip water', 'Deep breathing', 'Ginger tea', 'Avoid strong smells']
    },
    'vomiting': {
        'severity': 'moderate',
        'requires_911': False,
        'response': 'For vomiting: Stay hydrated, rest, avoid solid food initially. Seek care if blood in vomit, severe pain, or lasts over 6 hours.',
        'first_aid': ['Rest', 'Sip water gradually', 'Electrolyte drinks', 'No solid food at first', 'Monitor hydration']
    },
    'diarrhea': {
        'severity': 'mild',
        'requires_911': False,
        'response': 'For diarrhea: Stay hydrated, eat bland foods, rest. Seek care if bloody, severe pain, or lasts over 2 days.',
        'first_aid': ['Stay hydrated', 'Bland foods', 'Electrolyte drinks', 'Rest', 'Monitor symptoms']
    },
    'constipation': {
        'severity': 'mild',
        'requires_911': False,
        'response': 'For constipation: Drink more water, eat fiber-rich foods, exercise, take stool softener. Seek care if severe or lasts over a week.',
        'first_aid': ['Drink water', 'Eat fiber', 'Exercise', 'Stool softener', 'Prune juice']
    },
    'cuts': {
        'severity': 'mild',
        'requires_911': False,
        'response': 'For minor cuts: Wash with soap and water, apply pressure to stop bleeding, use antibiotic ointment, cover with bandage. Seek care for deep cuts.',
        'first_aid': ['Wash with soap/water', 'Apply pressure', 'Antibiotic ointment', 'Bandage', 'Monitor for infection']
    },
    'burn': {
        'severity': 'moderate',
        'requires_911': False,
        'response': 'For burns: Cool with water for 10+ minutes, remove tight items, cover with clean cloth. Seek medical care for severe burns.',
        'first_aid': ['Cool with water', 'Remove tight items', 'Cover with clean cloth', 'Pain relief', 'Seek care if severe']
    },
    'bruise': {
        'severity': 'mild',
        'requires_911': False,
        'response': 'For bruises: Apply ice for 10-15 minutes, elevate, wrap with elastic bandage. Take pain reliever. Swelling usually decreases in a few days.',
        'first_aid': ['Apply ice', 'Elevate', 'Elastic bandage', 'Pain relief', 'Rest']
    },
    'sprain': {
        'severity': 'moderate',
        'requires_911': False,
        'response': 'For sprains: RICE (Rest, Ice, Compression, Elevation). Take pain reliever. Seek care if severe pain or cannot bear weight.',
        'first_aid': ['Rest the area', 'Ice 10-15 minutes', 'Compression wrap', 'Elevation', 'Pain relief']
    },
    'strain': {
        'severity': 'mild',
        'requires_911': False,
        'response': 'For muscle strains: Rest, ice, compression, elevation. Gentle stretching after 48 hours. Seek care if severe.',
        'first_aid': ['Rest', 'Ice', 'Compression', 'Elevation', 'Gradual stretching']
    },
    'back pain': {
        'severity': 'moderate',
        'requires_911': False,
        'response': 'For back pain: Rest on firm surface, apply heat after 48 hours, stretch gently, take pain reliever. Seek care if severe or with numbness.',
        'first_aid': ['Rest', 'Heat therapy', 'Stretching', 'Pain relief', 'Good posture']
    },
    'stomach pain': {
        'severity': 'moderate',
        'requires_911': False,
        'response': 'For stomach pain: Rest, avoid food temporarily, drink clear fluids, apply heat. Seek care if severe, bloody stool, or fever.',
        'first_aid': ['Rest', 'Clear fluids', 'Heat compress', 'Bland foods', 'Pain relief']
    },
    'ear pain': {
        'severity': 'mild',
        'requires_911': False,
        'response': 'For ear pain: Warm compress, pain reliever, elevation. Avoid inserting objects. See doctor if fever, drainage, or hearing loss.',
        'first_aid': ['Warm compress', 'Pain relief', 'Elevation', 'Keep dry', 'See doctor']
    },
    'eye pain': {
        'severity': 'moderate',
        'requires_911': False,
        'response': 'For eye pain: Do not rub, flush with water if irritant, apply cool compress. See eye doctor urgently if severe or vision changes.',
        'first_aid': ['Do not rub', 'Flush with water', 'Cool compress', 'Close eye', 'See optometrist']
    },
    'toothache': {
        'severity': 'mild',
        'requires_911': False,
        'response': 'For toothache: Rinse with warm salt water, apply clove oil, take pain reliever, avoid hard foods. See dentist urgently.',
        'first_aid': ['Salt water rinse', 'Clove oil', 'Pain relief', 'Soft foods', 'See dentist']
    },
    'flu symptoms': {
        'severity': 'moderate',
        'requires_911': False,
        'response': 'For flu: Rest, stay hydrated, use antiviral medication if started early. Monitor for severe symptoms. Seek care if high fever or difficulty breathing.',
        'first_aid': ['Rest', 'Hydrate', 'Antiviral medication', 'Pain relief', 'Monitor fever']
    },
    'cold': {
        'severity': 'mild',
        'requires_911': False,
        'response': 'For cold: Rest, fluids, vitamin C, nasal drops. Most colds last 7-10 days. See doctor if symptoms worsen.',
        'first_aid': ['Rest', 'Hydrate', 'Vitamin C', 'Nasal saline', 'Warm liquids']
    },
    'congestion': {
        'severity': 'mild',
        'requires_911': False,
        'response': 'For congestion: Nasal saline, steam inhalation, decongestants, elevation. Use humidifier. Seek care if persistent.',
        'first_aid': ['Nasal saline', 'Steam inhalation', 'Elevation', 'Humidifier', 'Decongestant']
    },
    'runny nose': {
        'severity': 'mild',
        'requires_911': False,
        'response': 'For runny nose: Nasal saline spray, tissues, hydration. Usually resolves in a few days. See doctor if persists.',
        'first_aid': ['Nasal saline', 'Tissues', 'Hydrate', 'Rest', 'Humidifier']
    },
}

# Mental health response database
MENTAL_HEALTH_RESPONSES = {
    'suicidal': {
        'risk_level': 'crisis',
        'requires_crisis_support': True,
        'response': 'I hear you. You\'re not alone. PLEASE REACH OUT: National Suicide Prevention Lifeline 988 (call/text), Crisis Text Line (text HOME to 741741), or go to your nearest emergency room. Your life matters.',
        'resources': ['National Suicide Prevention Lifeline: 988', 'Crisis Text Line: Text HOME to 741741']
    },
    'self-harm': {
        'risk_level': 'crisis',
        'requires_crisis_support': True,
        'response': 'I\'m concerned about your safety. Self-harm is a sign you need support. Please call 988 or go to an emergency room. There are healthier coping strategies we can explore.',
        'resources': ['National Crisis Hotline: 988', 'Self-Injury Outreach & Support']
    },
    'anxious': {
        'risk_level': 'moderate',
        'requires_crisis_support': False,
        'response': 'Anxiety is treatable. Try: deep breathing (4-7-8 technique), progressive muscle relaxation, exercise, meditation. Consider speaking with a therapist. You\'re stronger than you think.',
        'coping_strategies': ['Deep breathing exercises', 'Progressive muscle relaxation', 'Physical exercise', 'Meditation', 'Journaling']
    },
    'anxiety disorder': {
        'risk_level': 'moderate',
        'requires_crisis_support': False,
        'response': 'Anxiety disorders are treatable with therapy and medication. Cognitive behavioral therapy is highly effective. Talk to a mental health professional about treatment options.',
        'coping_strategies': ['Therapy', 'Medication', 'Breathing exercises', 'Mindfulness', 'Exercise']
    },
    'panic attack': {
        'risk_level': 'moderate',
        'requires_crisis_support': False,
        'response': 'Panic attacks are frightening but not dangerous. Use grounding: 5 senses technique, deep breathing, remind yourself it will pass. Seek help for recurring attacks.',
        'coping_strategies': ['Grounding techniques', 'Deep breathing', '5-4-3-2-1 senses', 'Progressive relaxation', 'Professional help']
    },
    'depressed': {
        'risk_level': 'moderate',
        'requires_crisis_support': False,
        'response': 'What you\'re feeling is valid. Depression is treatable. Reach out: Talk to someone, see a therapist, try exercise, maintain routines. You don\'t have to face this alone.',
        'coping_strategies': ['Talk to someone you trust', 'See a mental health professional', 'Exercise regularly', 'Maintain daily routines', 'Practice self-compassion']
    },
    'major depression': {
        'risk_level': 'moderate',
        'requires_crisis_support': False,
        'response': 'Major depression is a serious condition but treatable. Therapy and medication work well. Please see a psychiatrist or therapist. Treatment can help you feel better.',
        'coping_strategies': ['Professional therapy', 'Medication', 'Regular exercise', 'Sleep routine', 'Social support']
    },
    'bipolar': {
        'risk_level': 'moderate',
        'requires_crisis_support': False,
        'response': 'Bipolar disorder is manageable with proper treatment. Medication, therapy, and routine are important. Work with a psychiatrist to find the right treatment plan.',
        'coping_strategies': ['Medication management', 'Therapy', 'Mood tracking', 'Sleep routine', 'Stress management']
    },
    'stressed': {
        'risk_level': 'mild',
        'requires_crisis_support': False,
        'response': 'Stress is normal, but managing it is important. Try: deep breathing, exercise, breaks, time with loved ones, hobbies. Break tasks into smaller steps.',
        'coping_strategies': ['Break tasks into steps', 'Take regular breaks', 'Exercise', 'Time in nature', 'Connect with others']
    },
    'work stress': {
        'risk_level': 'mild',
        'requires_crisis_support': False,
        'response': 'Work stress is common. Set boundaries, take breaks, talk to your manager, seek support. Don\'t let work consume your mental health.',
        'coping_strategies': ['Set work boundaries', 'Take regular breaks', 'Talk to manager', 'Work-life balance', 'Stress relief activities']
    },
    'lonely': {
        'risk_level': 'mild',
        'requires_crisis_support': False,
        'response': 'Loneliness is painful, but you can address it. Reach out to friends, join groups, volunteer, try online communities. You\'re worthy of connection.',
        'coping_strategies': ['Reach out to friends', 'Join groups/clubs', 'Volunteer', 'Online communities', 'Professional support']
    },
    'insomnia': {
        'risk_level': 'mild',
        'requires_crisis_support': False,
        'response': 'For insomnia: Maintain sleep schedule, avoid screens before bed, exercise, reduce caffeine. Try relaxation techniques. See doctor if persistent.',
        'coping_strategies': ['Sleep schedule', 'Avoid screens at night', 'Exercise during day', 'Meditation', 'Reduce caffeine']
    },
    'nightmares': {
        'risk_level': 'mild',
        'requires_crisis_support': False,
        'response': 'Nightmares can be distressing. Keep sleep routine, avoid horror before bed, practice relaxation. Talk to therapist if recurring from trauma.',
        'coping_strategies': ['Sleep routine', 'Relaxation before bed', 'Journaling', 'Therapy', 'Avoid triggers']
    },
    'ptsd': {
        'risk_level': 'moderate',
        'requires_crisis_support': False,
        'response': 'PTSD is treatable. Trauma-focused therapy (CPT, PE) and medication help. Please see a trauma specialist. You can heal from this.',
        'coping_strategies': ['Trauma-focused therapy', 'Medication', 'Grounding techniques', 'Support groups', 'Self-care']
    },
    'ocd': {
        'risk_level': 'mild',
        'requires_crisis_support': False,
        'response': 'OCD is treatable with therapy (ERP) and medication. The key is resisting compulsions. Seek help from an OCD specialist.',
        'coping_strategies': ['Exposure therapy', 'Medication', 'Resist compulsions', 'CBT', 'Support groups']
    },
    'eating disorder': {
        'risk_level': 'moderate',
        'requires_crisis_support': False,
        'response': 'Eating disorders are serious but treatable. Seek help from a specialist: therapist, nutritionist, doctor. Recovery is possible.',
        'coping_strategies': ['Professional treatment', 'Therapy', 'Nutritionist', 'Medical monitoring', 'Support group']
    },
    'body image': {
        'risk_level': 'mild',
        'requires_crisis_support': False,
        'response': 'Poor body image is common. Practice self-compassion, limit social media, focus on health not appearance. Therapy can help shift perspective.',
        'coping_strategies': ['Limit social media', 'Self-compassion', 'Focus on health', 'Therapy', 'Affirmations']
    },
    'grief': {
        'risk_level': 'mild',
        'requires_crisis_support': False,
        'response': 'Grief is a natural process. Allow yourself to feel, talk about it, honor memories. Support groups and therapy can help. Healing takes time.',
        'coping_strategies': ['Talk about your loss', 'Honor memories', 'Support groups', 'Therapy', 'Self-care']
    },
    'loss': {
        'risk_level': 'mild',
        'requires_crisis_support': False,
        'response': 'Loss is painful. It\'s okay to grieve. Reach out for support, take time, be patient with yourself. Counseling can help process the loss.',
        'coping_strategies': ['Talk to someone', 'Support group', 'Therapy', 'Journaling', 'Time and patience']
    },
    'relationship problems': {
        'risk_level': 'mild',
        'requires_crisis_support': False,
        'response': 'Relationship issues are common. Try communication, couples therapy, setting boundaries. Professional help can improve relationships.',
        'coping_strategies': ['Honest communication', 'Couples therapy', 'Set boundaries', 'Listen actively', 'Professional mediation']
    },
    'breakup': {
        'risk_level': 'moderate',
        'requires_crisis_support': False,
        'response': 'Breakups are painful. Allow yourself to grieve, lean on friends, practice self-care. Time and support help healing. Consider therapy if struggling.',
        'coping_strategies': ['Lean on friends', 'Self-care', 'No contact if needed', 'Therapy', 'New activities']
    },
    'social anxiety': {
        'risk_level': 'moderate',
        'requires_crisis_support': False,
        'response': 'Social anxiety is treatable. Therapy (CBT, exposure) and medication help. Start small, gradually face situations. You\'re not alone.',
        'coping_strategies': ['Gradual exposure', 'CBT therapy', 'Medication', 'Breathing exercises', 'Support group']
    },
    'phobia': {
        'risk_level': 'mild',
        'requires_crisis_support': False,
        'response': 'Phobias are treatable with exposure therapy. Gradual exposure to feared object helps. Therapy is very effective for phobias.',
        'coping_strategies': ['Exposure therapy', 'Breathing techniques', 'Gradual progression', 'Therapy', 'Education about fear']
    },
    'anger management': {
        'risk_level': 'mild',
        'requires_crisis_support': False,
        'response': 'Anger is normal. Try: pause before responding, deep breathing, exercise, journaling. Anger management therapy helps with strategies.',
        'coping_strategies': ['Pause before acting', 'Deep breathing', 'Exercise', 'Journaling', 'Therapy']
    },
    'low self-esteem': {
        'risk_level': 'mild',
        'requires_crisis_support': False,
        'response': 'Low self-esteem is changeable. Practice self-compassion, challenge negative thoughts, celebrate wins. Therapy helps build confidence.',
        'coping_strategies': ['Self-compassion', 'Challenge negative thoughts', 'Celebrate achievements', 'Therapy', 'Positive affirmations']
    },
    'perfectionism': {
        'risk_level': 'mild',
        'requires_crisis_support': False,
        'response': 'Perfectionism creates stress. Aim for progress not perfection. Set realistic goals. Therapy helps balance standards with self-acceptance.',
        'coping_strategies': ['Set realistic goals', 'Accept good enough', 'Focus on progress', 'Self-compassion', 'Therapy']
    },
    'imposter syndrome': {
        'risk_level': 'mild',
        'requires_crisis_support': False,
        'response': 'Imposter syndrome is common. You earned your success. Challenge self-doubt, talk to trusted people, remind yourself of achievements.',
        'coping_strategies': ['Document achievements', 'Talk to others', 'Challenge doubt', 'Celebrate wins', 'Therapy']
    },
    'workplace anxiety': {
        'risk_level': 'mild',
        'requires_crisis_support': False,
        'response': 'Workplace anxiety is manageable. Talk to HR if needed, practice breathing at work, set boundaries. Therapy can help with job stress.',
        'coping_strategies': ['Breathing exercises', 'Set boundaries', 'Talk to HR', 'Therapy', 'Workplace accommodations']
    },
    'social media anxiety': {
        'risk_level': 'mild',
        'requires_crisis_support': False,
        'response': 'Social media anxiety is real. Limit usage, unfollow negative accounts, remember most posts aren\'t reality. Digital detox helps.',
        'coping_strategies': ['Limit screen time', 'Unfollow negative accounts', 'Digital detox', 'Mindfulness', 'Real-world connections']
    },
    'shame': {
        'risk_level': 'mild',
        'requires_crisis_support': False,
        'response': 'Shame is painful but treatable. You\'re not defined by mistakes. Talk to someone, practice forgiveness, therapy helps process shame.',
        'coping_strategies': ['Talk about feelings', 'Self-forgiveness', 'Therapy', 'Shame resilience', 'Vulnerability']
    },
    'guilt': {
        'risk_level': 'mild',
        'requires_crisis_support': False,
        'response': 'Guilt can motivate change but shouldn\'t consume you. Distinguish warranted from unwarranted guilt. Make amends if needed, move forward.',
        'coping_strategies': ['Make amends if needed', 'Learn and move on', 'Self-forgiveness', 'Perspective', 'Therapy']
    },
}


def extract_keywords(message: str):
    """Extract keywords from message to match database responses."""
    message_lower = message.lower()
    keywords = []
    
    for keyword in list(MEDICAL_RESPONSES.keys()) + list(MENTAL_HEALTH_RESPONSES.keys()):
        if keyword in message_lower:
            keywords.append(keyword)
    
    return keywords


def call_free_ai(system: str, user_message: str, max_tokens=500):
    """100% free local AI - no external API calls needed."""
    return None  # Let process_free_ai_message handle the logic


def process_free_ai_message(message: str, chat_type: str = 'mental_health'):
    """Process message using 100% free local database - completely offline, no API keys needed."""
    try:
        keywords = extract_keywords(message)
        
        if chat_type == 'medical':
            # Check medical symptoms
            for keyword in keywords:
                if keyword in MEDICAL_RESPONSES:
                    resp = MEDICAL_RESPONSES[keyword]
                    return {
                        'response': resp['response'],
                        'severity_level': resp['severity'],
                        'requires_911': resp['requires_911'],
                        'first_aid': resp.get('first_aid', []),
                        'keywords': [keyword],
                        'sentiment': 'neutral',
                        'ai_source': 'free_local_ai'
                    }
            
            # Default medical response if no keywords match
            return {
                'response': 'I can help with medical information. Please describe your symptoms in more detail, and I\'ll provide guidance. For life-threatening emergencies, always CALL 911 IMMEDIATELY.',
                'severity_level': 'unknown',
                'requires_911': False,
                'first_aid': [],
                'keywords': keywords,
                'sentiment': 'neutral',
                'ai_source': 'free_local_ai'
            }
        
        else:  # mental_health
            # Check mental health concerns
            for keyword in keywords:
                if keyword in MENTAL_HEALTH_RESPONSES:
                    resp = MENTAL_HEALTH_RESPONSES[keyword]
                    return {
                        'response': resp['response'],
                        'risk_level': resp['risk_level'],
                        'requires_crisis_support': resp['requires_crisis_support'],
                        'identified_conditions': [keyword],
                        'coping_strategies': resp.get('coping_strategies', []),
                        'resources': resp.get('resources', []),
                        'ai_source': 'free_local_ai'
                    }
            
            # Default mental health response
            return {
                'response': 'I\'m here to support you. Please share what\'s on your mind, and I\'ll do my best to help. Remember, seeking professional help is a sign of strength.',
                'risk_level': 'none',
                'requires_crisis_support': False,
                'identified_conditions': keywords,
                'coping_strategies': [],
                'resources': [],
                'ai_source': 'free_local_ai'
            }
    
    except Exception as e:
        logger.exception(f'Free AI processing failed: {e}')
        return None
