"""
Medical Emergency AI Engine
Provides immediate assessment, guidance, and emergency response recommendations
for critical medical situations.
"""

import json
from datetime import datetime
from typing import Dict, List, Tuple

class EmergencyDetector:
    """Identifies life-threatening emergencies and severity levels."""
    
    # Critical/Life-threatening conditions (CALL 911 IMMEDIATELY)
    CRITICAL_KEYWORDS = {
        'chest pain': ['chest', 'heart attack', 'acute', 'severe chest'],
        'unconscious': ['unconscious', 'unresponsive', 'collapsed', 'fainted'],
        'severe bleeding': ['bleeding', 'hemorrhage', 'severe bleed', 'uncontrolled bleed'],
        'difficulty breathing': ['can\'t breathe', 'choking', 'asphyxia', 'respiratory distress'],
        'stroke': ['stroke', 'face drooping', 'arm weakness', 'speech difficulty'],
        'seizure': ['seizure', 'convulsion', 'fitting', 'epileptic'],
        'poisoning': ['poisoned', 'overdose', 'toxic', 'ingested'],
        'severe trauma': ['accident', 'crush injury', 'impalement', 'severe trauma'],
        'allergic reaction': ['anaphylaxis', 'severe allergy', 'throat closing'],
        'severe burns': ['severe burn', 'third degree', 'large burn area'],
    }
    
    # High Priority (GET MEDICAL HELP SOON - 2-4 hours)
    HIGH_PRIORITY_KEYWORDS = {
        'severe pain': ['severe pain', 'unbearable', 'excruciating', 'acute pain'],
        'abdominal pain': ['abdominal pain', 'stomach pain', 'belly pain', 'appendicitis'],
        'head injury': ['head injury', 'concussion', 'bump on head', 'head trauma'],
        'broken bone': ['fracture', 'broken bone', 'sprain', 'dislocation'],
        'eye injury': ['eye injury', 'chemical in eye', 'eye pain'],
        'severe infection': ['infection', 'sepsis', 'infected wound'],
        'vision changes': ['vision loss', 'blurred vision', 'sudden blindness'],
        'confusion': ['confusion', 'disorientation', 'altered mental state'],
    }
    
    # Moderate Priority (SEEK MEDICAL CARE - 24 hours)
    MODERATE_KEYWORDS = {
        'moderate pain': ['pain', 'ache', 'soreness', 'discomfort'],
        'nausea': ['nausea', 'vomiting', 'throwing up', 'sick'],
        'diarrhea': ['diarrhea', 'loose stool', 'intestinal issues'],
        'rash': ['rash', 'skin irritation', 'hives', 'allergic reaction'],
        'cold symptoms': ['cold', 'flu', 'cough', 'sore throat', 'congestion'],
        'mild fever': ['fever', 'temperature', '99-101 degrees'],
        'headache': ['headache', 'migraine', 'head pain'],
        'back pain': ['back pain', 'lower back', 'spine pain'],
    }

    @staticmethod
    def detect_severity(message: str) -> Dict:
        """
        Detect emergency severity level.
        Returns: {'level': 'critical'|'high'|'moderate'|'minor', 'category': str, 'keywords': list}
        """
        message_lower = message.lower()
        
        # Check critical
        for category, keywords in EmergencyDetector.CRITICAL_KEYWORDS.items():
            for keyword in keywords:
                if keyword in message_lower:
                    return {
                        'level': 'critical',
                        'category': category,
                        'keywords': [kw for kw in keywords if kw in message_lower],
                        'action': 'CALL 911 IMMEDIATELY'
                    }
        
        # Check high priority
        for category, keywords in EmergencyDetector.HIGH_PRIORITY_KEYWORDS.items():
            for keyword in keywords:
                if keyword in message_lower:
                    return {
                        'level': 'high',
                        'category': category,
                        'keywords': [kw for kw in keywords if kw in message_lower],
                        'action': 'Get medical help within 2-4 hours'
                    }
        
        # Check moderate
        for category, keywords in EmergencyDetector.MODERATE_KEYWORDS.items():
            for keyword in keywords:
                if keyword in message_lower:
                    return {
                        'level': 'moderate',
                        'category': category,
                        'keywords': [kw for kw in keywords if kw in message_lower],
                        'action': 'Seek medical care within 24 hours'
                    }
        
        return {
            'level': 'minor',
            'category': 'general_inquiry',
            'keywords': [],
            'action': 'Medical information/prevention'
        }


class FirstAidAdvisor:
    """Provides immediate first aid guidance for various medical situations."""
    
    FIRST_AID_PROTOCOLS = {
        'chest pain': {
            'steps': [
                'CALL 911 immediately if not already done',
                'Sit or lie down in a comfortable position',
                'Loosen tight clothing',
                'If prescribed nitroglycerin, take it as directed',
                'Try to stay calm and slow your breathing',
                'Don\'t delay calling emergency services',
            ],
            'do_nots': [
                'Don\'t ignore the pain - chest pain is serious',
                'Don\'t drive yourself to hospital if severe',
                'Don\'t eat or drink (in case surgery needed)',
                'Don\'t exert yourself',
            ]
        },
        'severe bleeding': {
            'steps': [
                'Apply direct pressure with clean cloth/gauze',
                'Elevate the wound above the heart if possible',
                'Apply pressure for 10-15 minutes; do not remove soaked dressings',
                'Call 911 if bleeding is severe or uncontrolled',
                'Use a tourniquet only if limb bleeding is life-threatening and direct pressure fails',
            ],
            'do_nots': [
                'Don\'t remove embedded objects',
                'Don\'t probe the wound',
                'Don\'t use tourniquets for minor wounds',
                'Don\'t leave person alone',
            ]
        },
        'choking': {
            'steps': [
                'Encourage person to cough forcefully',
                'If no relief, perform Heimlich maneuver:',
                '  - Stand behind person',
                '  - Place fist above navel, below ribcage',
                '  - Grasp fist with other hand',
                '  - Press hard into abdomen with quick upward thrusts',
                'Repeat until object is dislodged',
                'Call 911 if unsuccessful after 1 minute',
            ],
            'do_nots': [
                'Don\'t perform back blows on adults',
                'Don\'t delay - choking is life-threatening',
                'Don\'t give food/drink if choking',
            ]
        },
        'burns': {
            'steps': [
                'Stop the burning (remove from heat source)',
                'Cool the burn with cool (not cold) running water for 15-20 minutes',
                'Remove jewelry and tight clothing',
                'Cover with clean, dry cloth',
                'Take over-the-counter pain reliever if conscious',
                'Do not apply ice directly',
            ],
            'do_nots': [
                'Don\'t use ice directly on skin',
                'Don\'t apply ointments or butter',
                'Don\'t pop blisters',
                'Don\'t apply bandages if skin is sloughing',
            ]
        },
        'broken bone': {
            'steps': [
                'CALL 911 if severe or affecting neck/spine',
                'Immobilize the injured area',
                'Apply ice wrapped in cloth (not directly)',
                'Elevate the injured limb if possible',
                'Support the injury with sling or splint',
                'Monitor for numbness or discoloration',
            ],
            'do_nots': [
                'Don\'t move the injured area unnecessarily',
                'Don\'t apply direct pressure on the bone',
                'Don\'t apply ice directly to skin',
                'Don\'t drive if leg injury - call ambulance',
            ]
        },
        'unconsciousness': {
            'steps': [
                'CALL 911 immediately',
                'Check responsiveness by shouting and shaking shoulders',
                'Check breathing and pulse (max 10 seconds)',
                'If not breathing, start CPR:',
                '  - Push hard and fast on chest center at 100-120 compressions/min',
                '  - Give 30 chest compressions then 2 rescue breaths',
                'Place in recovery position if breathing but unconscious',
                'Do not leave person alone',
            ],
            'do_nots': [
                'Don\'t move if neck/spine injury suspected',
                'Don\'t give food or drink',
                'Don\'t delay calling 911',
            ]
        },
    }

    @staticmethod
    def get_first_aid(condition: str) -> Dict:
        """Get first aid protocol for a condition."""
        condition_lower = condition.lower()
        
        for condition_key, protocol in FirstAidAdvisor.FIRST_AID_PROTOCOLS.items():
            if condition_key in condition_lower:
                return {
                    'condition': condition_key,
                    'protocol': protocol,
                    'important': 'CALL 911 if unsure or condition worsens'
                }
        
        return {
            'condition': 'unknown',
            'protocol': {
                'steps': ['Seek professional medical help', 'Do not delay contacting healthcare provider'],
                'do_nots': []
            },
            'important': 'When in doubt, contact emergency services'
        }


class MedicalInfoProvider:
    """Provides medical information, prevention, and health education."""
    
    MEDICAL_CONDITIONS = {
        'diabetes': {
            'definition': 'Condition affecting blood sugar regulation',
            'symptoms': ['increased thirst', 'frequent urination', 'fatigue', 'blurred vision'],
            'prevention': ['maintain healthy weight', 'exercise regularly', 'eat balanced diet', 'limit sugar'],
            'management': ['monitor blood sugar', 'take medications as prescribed', 'regular check-ups'],
            'emergency_signs': ['confusion', 'rapid breathing', 'fruity smell on breath'],
        },
        'hypertension': {
            'definition': 'High blood pressure that can damage organs',
            'symptoms': ['usually no symptoms', 'occasional headaches', 'dizziness'],
            'prevention': ['reduce salt intake', 'exercise', 'maintain weight', 'limit alcohol'],
            'management': ['monitor BP regularly', 'take medications', 'lifestyle changes'],
            'emergency_signs': ['severe headache', 'vision changes', 'chest pain'],
        },
        'heart disease': {
            'definition': 'Condition affecting heart function',
            'symptoms': ['chest pain', 'shortness of breath', 'fatigue', 'palpitations'],
            'prevention': ['exercise regularly', 'eat heart-healthy diet', 'manage stress', 'no smoking'],
            'management': ['regular cardiology care', 'medications', 'cardiac rehab'],
            'emergency_signs': ['severe chest pain', 'difficulty breathing', 'loss of consciousness'],
        },
        'asthma': {
            'definition': 'Chronic respiratory condition',
            'symptoms': ['wheezing', 'shortness of breath', 'chest tightness', 'persistent cough'],
            'prevention': ['avoid triggers', 'use inhaler correctly', 'reduce allergens'],
            'management': ['use rescue inhaler', 'controller medications', 'trigger avoidance'],
            'emergency_signs': ['severe breathing difficulty', 'blue lips', 'inability to speak'],
        },
    }

    @staticmethod
    def get_info(condition: str) -> Dict:
        """Get medical information about a condition."""
        condition_lower = condition.lower()
        
        for condition_key, info in MedicalInfoProvider.MEDICAL_CONDITIONS.items():
            if condition_key in condition_lower:
                return {
                    'condition': condition_key,
                    'information': info,
                    'disclaimer': 'This is educational information. Always consult healthcare provider.'
                }
        
        return {
            'condition': condition,
            'information': None,
            'disclaimer': 'Consult a healthcare professional for specific conditions'
        }


class MedicalResponseGenerator:
    """Generates appropriate responses based on medical severity and context."""
    
    RESPONSE_TEMPLATES = {
        'critical': {
            'tone': 'urgent',
            'template': 'EMERGENCY - {action}\n\n{details}\n\nFirst Aid:\n{first_aid}\n\nIMPORTANT: Do not delay emergency services.',
            'opening': 'This appears to be a MEDICAL EMERGENCY.'
        },
        'high': {
            'tone': 'concerned',
            'template': 'URGENT - {action}\n\n{details}\n\nFirst Aid:\n{first_aid}\n\nPlease seek medical help soon.',
            'opening': 'This requires prompt medical attention.'
        },
        'moderate': {
            'tone': 'helpful',
            'template': '{action}\n\n{details}\n\nSuggested Care:\n{first_aid}',
            'opening': 'You should see a healthcare provider.'
        },
        'minor': {
            'tone': 'informative',
            'template': 'Medical Information:\n\n{details}\n\nSelf-Care:\n{first_aid}',
            'opening': 'Here\'s helpful medical information.'
        }
    }

    @staticmethod
    def generate_response(severity: Dict, condition: str, message: str) -> Dict:
        """Generate comprehensive medical response."""
        level = severity['level']
        template_info = MedicalResponseGenerator.RESPONSE_TEMPLATES[level]
        
        # Get first aid
        first_aid_info = FirstAidAdvisor.get_first_aid(condition)
        first_aid_text = '\n'.join(['- ' + step for step in first_aid_info['protocol']['steps'][:3]])
        
        # Get medical info
        medical_info = MedicalInfoProvider.get_info(condition)
        details = f"Condition: {severity['category']}\nSeverity: {level.upper()}"
        
        response_text = template_info['opening'] + '\n\n'
        response_text += f"Action Required: {severity['action']}\n\n"
        response_text += f"First Aid Steps:\n{first_aid_text}\n\n"
        
        if level == 'critical':
            response_text += "⚠️ CALL 911 IMMEDIATELY - Do not delay!\n"
        
        return {
            'response': response_text,
            'severity': level,
            'category': severity['category'],
            'action': severity['action'],
            'first_aid': first_aid_info,
            'timestamp': datetime.now().isoformat()
        }


def process_medical_emergency(message: str, user_history: List[Dict] = None) -> Dict:
    """
    Main function to process medical emergency queries.
    
    Args:
        message: User's medical emergency description
        user_history: Previous messages in conversation (for context)
    
    Returns:
        Comprehensive medical response with guidance and recommendations
    """
    if user_history is None:
        user_history = []
    
    # Detect severity
    severity = EmergencyDetector.detect_severity(message)
    
    # Generate response
    response = MedicalResponseGenerator.generate_response(
        severity,
        severity['category'],
        message
    )
    
    return {
        'success': True,
        'message': message,
        'severity_level': severity['level'],
        'severity_category': severity['category'],
        'action': severity['action'],
        'response': response['response'],
        'first_aid': response['first_aid'],
        'keywords': severity['keywords'],
        'requires_911': severity['level'] in ['critical', 'high'],
        'timestamp': datetime.now().isoformat()
    }
