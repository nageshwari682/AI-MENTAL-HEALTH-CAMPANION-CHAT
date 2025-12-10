"""
Enhanced Mental Health AI Engine
Advanced features for mental wellness support, coping strategies, and crisis intervention.
"""

import json
from datetime import datetime
from typing import Dict, List, Tuple

class MentalHealthAssessment:
    """Comprehensive mental health assessment and screening."""
    
    # Crisis Risk Indicators
    CRISIS_KEYWORDS = {
        'suicidal': ['suicide', 'suicidal', 'suicidal thoughts', 'kill myself', 'end my life', 'not worth living', 'want to die'],
        'self_harm': ['self harm', 'cutting', 'hurt myself', 'abuse myself'],
        'severe_depression': ['hopeless', 'worthless', 'give up', 'nothing matters'],
        'severe_anxiety': ['panic attack', 'can\'t breathe', 'dying', 'heart attack feeling'],
        'abuse': ['abuse', 'violence', 'hitting', 'assault'],
    }
    
    # Mental Health Conditions
    CONDITIONS = {
        'depression': {
            'symptoms': ['persistent sadness', 'loss of interest', 'lost interest', 'sleep issues', 'fatigue', 'worthlessness'],
            'severity_indicators': ['suicidal thoughts', 'unable to function', 'complete loss of interest'],
            'severity_indicators_extra': ['hopeless'],
            'coping_strategies': ['exercise', 'social connection', 'therapy', 'medication'],
            'resources': ['988 Suicide & Crisis Lifeline', 'NAMI helpline', 'Psychology Today therapist finder'],
        },
        'anxiety': {
            'symptoms': ['excessive worry', 'restlessness', 'rapid heartbeat', 'sweating', 'panic'],
            'severity_indicators': ['panic attacks', 'agoraphobia', 'unable to work/school'],
            'coping_strategies': ['breathing exercises', 'meditation', 'grounding techniques', 'therapy'],
            'resources': ['Anxiety & Depression Association of America', 'crisis text line', 'therapist'],
        },
        'stress': {
            'symptoms': ['tension', 'irritability', 'difficulty concentrating', 'fatigue'],
            'severity_indicators': ['affecting health', 'affecting relationships', 'unable to cope'],
            'coping_strategies': ['relaxation', 'time management', 'exercise', 'social support'],
            'resources': ['stress management apps', 'therapist', 'support groups'],
        },
        'ptsd': {
            'symptoms': ['flashbacks', 'nightmares', 'hypervigilance', 'avoidance', 'emotional numbness'],
            'severity_indicators': ['severe distress', 'major life disruption', 'suicidal thoughts'],
            'coping_strategies': ['trauma therapy (EMDR)', 'support groups', 'grounding techniques'],
            'resources': ['National Center for PTSD', 'trauma-informed therapist', 'veteran services'],
        },
        'bipolar': {
            'symptoms': ['mood swings', 'high energy', 'low energy', 'impulsive behavior'],
            'severity_indicators': ['manic episode', 'severe depression', 'safety risk'],
            'coping_strategies': ['mood tracking', 'medication', 'therapy', 'sleep management'],
            'resources': ['bipolar support groups', 'psychiatrist', 'mood tracking apps'],
        },
    }

    @staticmethod
    def assess_risk(message: str) -> Dict:
        """Assess crisis/safety risk level."""
        message_lower = message.lower()
        
        risk_level = 'none'
        risk_factors = []
        
        for category, keywords in MentalHealthAssessment.CRISIS_KEYWORDS.items():
            for keyword in keywords:
                if keyword in message_lower:
                    risk_level = 'crisis'
                    risk_factors.append(category)
        
        return {
            'risk_level': risk_level,
            'risk_factors': list(set(risk_factors)),
            'requires_crisis_support': risk_level == 'crisis'
        }

    @staticmethod
    def identify_condition(message: str) -> List[str]:
        """Identify potential mental health conditions from message."""
        identified = []
        message_lower = message.lower()
        
        for condition, data in MentalHealthAssessment.CONDITIONS.items():
            # Check symptoms and severity indicators for matches
            matched = False
            for symptom in data.get('symptoms', []):
                if symptom in message_lower:
                    identified.append(condition)
                    matched = True
                    break
            if matched:
                continue
            for indicator in data.get('severity_indicators', []):
                if indicator in message_lower:
                    identified.append(condition)
                    break
            # Check extra indicators if present
            for indicator in data.get('severity_indicators_extra', []):
                if indicator in message_lower and condition not in identified:
                    identified.append(condition)
                    break
        
        return identified if identified else ['general_mental_health']


class CopingStrategyProvider:
    """Provides evidence-based coping strategies and techniques."""
    
    STRATEGIES = {
        'breathing_exercise': {
            'name': '4-7-8 Breathing Technique',
            'description': 'Calms nervous system and reduces anxiety',
            'steps': [
                'Sit comfortably with back straight',
                'Close your mouth and inhale through nose for count of 4',
                'Hold your breath for count of 7',
                'Exhale completely through mouth for count of 8',
                'Repeat 4 times',
            ],
            'when_to_use': ['anxiety', 'panic attacks', 'insomnia', 'stress'],
            'duration': '5 minutes'
        },
        'grounding_5_senses': {
            'name': '5 Senses Grounding Technique',
            'description': 'Brings you back to present moment during anxiety/flashbacks',
            'steps': [
                'Name 5 things you can SEE',
                'Name 4 things you can TOUCH',
                'Name 3 things you can HEAR',
                'Name 2 things you can SMELL',
                'Name 1 thing you can TASTE',
            ],
            'when_to_use': ['anxiety', 'flashbacks', 'dissociation', 'panic'],
            'duration': '5 minutes'
        },
        'progressive_muscle_relaxation': {
            'name': 'Progressive Muscle Relaxation',
            'description': 'Releases physical tension and reduces anxiety',
            'steps': [
                'Start with feet: tense for 5 seconds, release',
                'Move to calves: tense for 5 seconds, release',
                'Continue up through legs, abdomen, chest, arms, shoulders',
                'End with face: tense for 5 seconds, release',
                'Notice the sensation of relaxation',
            ],
            'when_to_use': ['stress', 'anxiety', 'muscle tension', 'insomnia'],
            'duration': '10 minutes'
        },
        'mindfulness_meditation': {
            'name': 'Mindfulness Meditation',
            'description': 'Reduces rumination and increases present-moment awareness',
            'steps': [
                'Sit comfortably in quiet space',
                'Focus on your natural breath',
                'When mind wanders, gently bring focus back to breath',
                'Notice thoughts without judgment - let them pass',
                'Continue for 5-20 minutes',
            ],
            'when_to_use': ['anxiety', 'depression', 'stress', 'rumination'],
            'duration': '5-20 minutes'
        },
        'journaling': {
            'name': 'Therapeutic Journaling',
            'description': 'Processes emotions and clarifies thoughts',
            'steps': [
                'Write continuously for 10-15 minutes without censoring',
                'Don\'t worry about grammar or spelling',
                'Write whatever comes to mind about your feelings',
                'No one else needs to read this',
                'Review later to identify patterns',
            ],
            'when_to_use': ['depression', 'anxiety', 'processing emotions', 'self-reflection'],
            'duration': '15 minutes'
        },
        'cbp_thought_challenging': {
            'name': 'Cognitive Behavioral Pattern - Thought Challenging',
            'description': 'Identifies and challenges negative thought patterns',
            'steps': [
                'Identify the negative thought',
                'Question its validity: Is this 100% true?',
                'Look for evidence for and against the thought',
                'Develop a more balanced, realistic thought',
                'Notice how this changes your mood',
            ],
            'when_to_use': ['anxiety', 'depression', 'self-doubt', 'negative thinking'],
            'duration': '10 minutes'
        },
    }

    @staticmethod
    def get_strategy_for_symptom(symptom: str) -> Dict:
        """Get coping strategy recommendations for specific symptom."""
        best_strategies = []
        
        for strategy_key, strategy in CopingStrategyProvider.STRATEGIES.items():
            if symptom in strategy['when_to_use']:
                best_strategies.append(strategy)
        
        if not best_strategies:
            return {
                'found': False,
                'strategies': []
            }
        
        return {
            'found': True,
            'strategies': best_strategies,
            'recommendation': best_strategies[0] if best_strategies else None
        }


class MentalHealthResourceConnector:
    """Connects users to appropriate mental health resources."""
    
    RESOURCES = {
        'crisis': {
            'name': '988 Suicide & Crisis Lifeline',
            'type': 'crisis',
            'description': '24/7 free and confidential support',
            'contact': 'Call or text 988',
            'available': '24/7',
            'for_conditions': ['suicidal thoughts', 'severe depression', 'severe anxiety']
        },
        'crisis_text': {
            'name': 'Crisis Text Line',
            'type': 'crisis',
            'description': 'Text-based crisis support',
            'contact': 'Text HOME to 741741',
            'available': '24/7',
            'for_conditions': ['suicidal thoughts', 'self harm', 'mental health crisis']
        },
        'nami': {
            'name': 'NAMI (National Alliance on Mental Illness)',
            'type': 'support',
            'description': 'Support groups and education for mental health conditions',
            'contact': 'nami.org or 1-800-950-NAMI',
            'available': 'Daily',
            'for_conditions': ['depression', 'anxiety', 'bipolar', 'ptsd']
        },
        'adaa': {
            'name': 'ADAA (Anxiety & Depression Association)',
            'type': 'support',
            'description': 'Resources for anxiety and depression',
            'contact': 'adaa.org',
            'available': 'Online',
            'for_conditions': ['anxiety', 'depression']
        },
        'therapist_finder': {
            'name': 'Psychology Today Therapist Finder',
            'type': 'professional',
            'description': 'Find licensed therapists in your area',
            'contact': 'psychologytoday.com',
            'available': 'Online search',
            'for_conditions': ['all conditions']
        },
        'meditation_apps': {
            'name': 'Meditation & Mindfulness Apps',
            'type': 'self_help',
            'description': 'Headspace, Calm, Insight Timer - guided meditations',
            'contact': 'App stores',
            'available': 'Anytime',
            'for_conditions': ['anxiety', 'stress', 'insomnia']
        },
    }

    @staticmethod
    def get_resources_for_condition(condition: str) -> List[Dict]:
        """Get resources for specific mental health condition."""
        relevant_resources = []
        
        for resource_key, resource in MentalHealthResourceConnector.RESOURCES.items():
            if condition in resource['for_conditions'] or 'all conditions' in resource['for_conditions']:
                relevant_resources.append(resource)
        
        return relevant_resources


class MentalHealthResponseGenerator:
    """Generates compassionate, evidence-based mental health responses."""
    
    RESPONSE_TEMPLATES = {
        'crisis': {
            'opening': 'I\'m concerned about what you\'ve shared. Your safety is important.',
            'action': 'IMMEDIATE HELP AVAILABLE',
            'resources': True,
            'tone': 'urgent and caring'
        },
        'severe': {
            'opening': 'What you\'re experiencing sounds really difficult. I want to help.',
            'action': 'STRONG PROFESSIONAL SUPPORT RECOMMENDED',
            'resources': True,
            'tone': 'empathetic and supportive'
        },
        'moderate': {
            'opening': 'Thank you for sharing. Many people experience what you\'re going through.',
            'action': 'PROFESSIONAL SUPPORT RECOMMENDED',
            'resources': True,
            'tone': 'understanding and helpful'
        },
        'mild': {
            'opening': 'I understand this is challenging for you.',
            'action': 'SELF-CARE AND SUPPORT',
            'resources': False,
            'tone': 'supportive and informative'
        },
    }

    @staticmethod
    def generate_response(risk_assessment: Dict, condition: str, message: str) -> Dict:
        """Generate comprehensive mental health response."""
        
        if risk_assessment['requires_crisis_support']:
            severity = 'crisis'
        else:
            severity = 'moderate'
        
        template = MentalHealthResponseGenerator.RESPONSE_TEMPLATES[severity]
        
        response_text = template['opening'] + '\n\n'
        response_text += f"{template['action']}\n\n"
        
        # Add coping strategies
        strategies = CopingStrategyProvider.get_strategy_for_symptom(condition)
        if strategies['found'] and strategies['recommendation']:
            strategy = strategies['recommendation']
            response_text += f"Try this: {strategy['name']}\n"
            response_text += f"Duration: {strategy['duration']}\n\n"
        
        # Add resources
        if template['resources']:
            response_text += "Resources available:\n"
            resources = MentalHealthResourceConnector.get_resources_for_condition(condition)
            for resource in resources[:2]:
                response_text += f"- {resource['name']}: {resource['contact']}\n"
        
        return {
            'response': response_text,
            'severity': severity,
            'coping_strategies': strategies.get('strategies', []),
            'resources': MentalHealthResourceConnector.get_resources_for_condition(condition),
        }


def process_mental_health_query(message: str, user_history: List[Dict] = None) -> Dict:
    """
    Main function to process mental health queries.
    
    Args:
        message: User's mental health concern
        user_history: Previous messages in conversation
    
    Returns:
        Comprehensive mental health response with support resources
    """
    if user_history is None:
        user_history = []
    
    # Assess risk
    risk_assessment = MentalHealthAssessment.assess_risk(message)
    
    # Identify condition
    conditions = MentalHealthAssessment.identify_condition(message)
    primary_condition = conditions[0] if conditions else 'general_mental_health'
    
    # Generate response
    response = MentalHealthResponseGenerator.generate_response(
        risk_assessment,
        primary_condition,
        message
    )
    
    return {
        'success': True,
        'message': message,
        'risk_level': risk_assessment['risk_level'],
        'risk_factors': risk_assessment['risk_factors'],
        'identified_conditions': conditions,
        'response': response['response'],
        'coping_strategies': response['coping_strategies'],
        'resources': response['resources'],
        'requires_crisis_support': risk_assessment['requires_crisis_support'],
        'timestamp': datetime.now().isoformat()
    }
