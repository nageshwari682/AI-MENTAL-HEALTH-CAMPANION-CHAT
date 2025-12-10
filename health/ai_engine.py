"""
Advanced AI Chatbot Engine for Mental Health Support
Features:
- Sentiment analysis and mood tracking
- Context-aware responses based on conversation history
- Keyword extraction and topic detection
- Personalized responses based on user history
- Mental health resources and exercise recommendations
"""

import re
from collections import Counter
from datetime import datetime, timedelta
from typing import List, Dict, Tuple


class SentimentAnalyzer:
    """Simple sentiment analyzer for user messages."""
    
    POSITIVE_WORDS = {
        'good', 'great', 'excellent', 'amazing', 'wonderful', 'happy', 'joyful',
        'peaceful', 'calm', 'relieved', 'better', 'improved', 'grateful', 'thankful',
        'hope', 'hopeful', 'confident', 'strong', 'brave', 'love', 'grateful'
    }
    
    NEGATIVE_WORDS = {
        'bad', 'terrible', 'awful', 'horrible', 'sad', 'depressed', 'anxious',
        'stressed', 'worried', 'scared', 'afraid', 'lonely', 'lost', 'broken',
        'hurt', 'pain', 'suffering', 'hopeless', 'worthless', 'useless', 'hate',
        'angry', 'frustrated', 'exhausted', 'tired', 'overwhelmed', 'panic'
    }

    @staticmethod
    def analyze(text: str) -> str:
        """Analyze sentiment of text. Returns: positive, neutral, or negative"""
        if not text:
            return 'neutral'
        # Normalize text and extract word tokens to avoid punctuation issues
        tokens = re.findall(r"\b\w+\b", text.lower())
        words = set(tokens)

        positive_count = len(words & SentimentAnalyzer.POSITIVE_WORDS)
        negative_count = len(words & SentimentAnalyzer.NEGATIVE_WORDS)
        
        if positive_count > negative_count:
            return 'positive'
        elif negative_count > positive_count:
            return 'negative'
        else:
            return 'neutral'


class KeywordExtractor:
    """Extract key topics and keywords from user messages."""
    
    MENTAL_HEALTH_KEYWORDS = {
        'anxiety': ['anxious', 'anxiety', 'worried', 'nervous', 'panic'],
        'depression': ['depressed', 'depression', 'sad', 'down', 'blue'],
        'stress': ['stressed', 'stress', 'overwhelmed', 'pressure', 'tension'],
        'sleep': ['sleep', 'insomnia', 'tired', 'exhausted', 'rest'],
        'work': ['work', 'job', 'career', 'boss', 'office', 'workplace'],
        'relationship': ['relationship', 'partner', 'family', 'friend', 'love'],
        'self': ['self', 'myself', 'me', 'i', 'myself', 'self-worth', 'confidence'],
        'health': ['health', 'physical', 'exercise', 'fitness', 'body'],
        'gratitude': ['grateful', 'thankful', 'appreciate', 'blessed'],
        'mindfulness': ['meditation', 'breathing', 'mindful', 'present', 'moment'],
    }

    @staticmethod
    def extract(text: str) -> List[str]:
        """Extract keywords from text"""
        text_lower = text.lower()
        found_keywords = []
        
        for category, keywords in KeywordExtractor.MENTAL_HEALTH_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text_lower:
                    found_keywords.append(category)
                    break  # Only add category once
        
        return found_keywords if found_keywords else ['general']


class AIResponseGenerator:
    """Generate empathetic, context-aware AI responses."""
    
    # Response templates for different situations
    TEMPLATES = {
        'anxiety': [
            "I hear that you're feeling anxious. That's a natural emotion, and it's okay to feel this way. Let's explore what's triggering this feeling.",
            "Anxiety can be overwhelming, but remember that it's temporary. Have you tried any grounding techniques like the 5-4-3-2-1 method?",
            "Your feelings are valid. When anxiety strikes, it can help to take slow, deep breaths. Would you like to try a breathing exercise together?",
        ],
        'depression': [
            "I'm sorry you're feeling down. Depression is a real struggle, and reaching out like this is a positive step.",
            "What you're feeling matters. Small steps like talking about it can help. Can you tell me what's been weighing on you?",
            "Remember, these feelings are temporary, even though they feel permanent right now. You have strength inside you.",
        ],
        'stress': [
            "It sounds like you're carrying a lot right now. Stress is your body's response to demands. Let's break things down into manageable parts.",
            "When stress builds up, it helps to identify what's in your control and what's not. What's one thing you can control right now?",
            "You're dealing with a lot, and that takes courage. Would relaxation exercises help you decompress?",
        ],
        'positive': [
            "That's wonderful! I'm so glad you're feeling good. Keep nurturing this positive energy!",
            "It sounds like you're in a great place right now. This is fantastic! What's been helping you feel this way?",
            "Your positivity is inspiring! How can we help you maintain this wonderful feeling?",
        ],
        'general': [
            "Thank you for sharing that with me. Tell me more about how you're feeling.",
            "I appreciate you opening up. What would help you most right now?",
            "You're doing great by talking about this. I'm here to listen and support you.",
            "That's important. How is that affecting you day-to-day?",
            "I understand. Can you share more about what's on your mind?",
        ],
        'sleep': [
            "Sleep is so important for our mental health. Are you having trouble sleeping? Let's explore some relaxation techniques.",
            "Quality rest is vital for your wellbeing. Would you like some tips for better sleep hygiene?",
            "Being tired can amplify other emotions. Would a guided meditation help you relax?",
        ],
        'gratitude': [
            "It's beautiful that you're focusing on gratitude. This perspective can really shift our mood. Keep noticing the good things!",
            "Gratitude practice is powerful for mental health. You're building a positive mindset!",
            "This appreciation is wonderful. How does it feel to focus on what you're grateful for?",
        ],
    }

    @staticmethod
    def generate(user_message: str, sentiment: str, keywords: List[str], 
                recent_topics: List[str], user_mood: str) -> Tuple[str, str]:
        """
        Generate a response based on user input and context.
        Returns: (response, response_type)
        """
        # Determine primary topic
        primary_topic = keywords[0] if keywords else 'general'
        
        # If user is positive, reinforce that
        if sentiment == 'positive':
            primary_topic = 'positive'
        
        # Get appropriate template
        templates = AIResponseGenerator.TEMPLATES.get(primary_topic, AIResponseGenerator.TEMPLATES['general'])
        
        # Select response (cycle through based on time for variety)
        import time
        response_index = int(time.time()) % len(templates)
        response = templates[response_index]
        
        # Add personalization based on user mood
        if user_mood in ['stressed', 'anxious', 'depressed']:
            response += " Remember, you're not alone in this."
        elif user_mood == 'good':
            response += " Keep building on this positive momentum!"
        
        return response, primary_topic

    @staticmethod
    def recommend_exercise(keywords: List[str], user_mood: str) -> Dict:
        """Recommend exercises based on context."""
        exercise_map = {
            'anxiety': {
                'type': 'breathing',
                'name': 'Box Breathing',
                'description': 'Breathe in for 4 counts, hold for 4, breathe out for 4, hold for 4.'
            },
            'stress': {
                'type': 'meditation',
                'name': 'Guided Body Scan Meditation',
                'description': 'Release tension from every part of your body.'
            },
            'depression': {
                'type': 'coping',
                'name': 'Journaling Prompts',
                'description': 'Write freely about your feelings and what you are grateful for.'
            },
            'sleep': {
                'type': 'meditation',
                'name': '4-7-8 Breathing for Sleep',
                'description': 'A scientifically proven technique to help you fall asleep faster.'
            },
        }
        
        primary_topic = keywords[0] if keywords else 'general'
        return exercise_map.get(primary_topic, {
            'type': 'breathing',
            'name': '5-4-3-2-1 Grounding Technique',
            'description': 'Bring yourself back to the present moment with this sensory technique.'
        })

    @staticmethod
    def detect_crisis_keywords(message: str) -> bool:
        """Detect if message contains crisis-level keywords."""
        crisis_words = [
            'suicide', 'kill myself', 'harm', 'hurt myself', 'give up',
            'end it', 'can\'t go on', 'hopeless', 'worthless', 'no reason'
        ]
        message_lower = message.lower()
        return any(word in message_lower for word in crisis_words)


class ConversationMemory:
    """Manages conversation context and history."""
    
    def __init__(self, messages: List[Dict] = None):
        self.messages = messages or []
    
    def add_message(self, role: str, content: str, sentiment: str = None, keywords: List[str] = None):
        """Add a message to memory."""
        self.messages.append({
            'role': role,
            'content': content,
            'sentiment': sentiment,
            'keywords': keywords or [],
            'timestamp': datetime.now().isoformat()
        })
    
    def get_context_summary(self) -> Dict:
        """Get a summary of the conversation context."""
        if not self.messages:
            return {'main_topics': [], 'sentiment_trend': 'neutral', 'message_count': 0}
        
        all_keywords = []
        sentiments = []
        
        for msg in self.messages[-10:]:  # Last 10 messages
            all_keywords.extend(msg.get('keywords', []))
            if msg.get('sentiment'):
                sentiments.append(msg['sentiment'])
        
        # Most common topics
        main_topics = [topic for topic, _ in Counter(all_keywords).most_common(3)]
        
        # Sentiment trend
        if sentiments:
            positive_count = sentiments.count('positive')
            negative_count = sentiments.count('negative')
            if positive_count > negative_count:
                sentiment_trend = 'positive'
            elif negative_count > positive_count:
                sentiment_trend = 'negative'
            else:
                sentiment_trend = 'neutral'
        else:
            sentiment_trend = 'neutral'
        
        return {
            'main_topics': main_topics,
            'sentiment_trend': sentiment_trend,
            'message_count': len(self.messages)
        }
    
    def get_recent_topics(self) -> List[str]:
        """Get recently discussed topics."""
        all_keywords = []
        for msg in self.messages[-5:]:  # Last 5 messages
            all_keywords.extend(msg.get('keywords', []))
        return all_keywords


def process_user_message(user_message: str, recent_messages: List[Dict], user_mood: str) -> Dict:
    """
    Main function to process user message and generate AI response.
    
    Args:
        user_message: The user's input message
        recent_messages: List of recent chat messages for context
        user_mood: Current user mood
    
    Returns:
        Dictionary with response and metadata
    """
    # Analyze sentiment
    sentiment = SentimentAnalyzer.analyze(user_message)
    
    # Extract keywords
    keywords = KeywordExtractor.extract(user_message)
    
    # Check for crisis indicators
    is_crisis = AIResponseGenerator.detect_crisis_keywords(user_message)
    
    # Get recent topics
    memory = ConversationMemory(recent_messages)
    recent_topics = memory.get_recent_topics()
    
    # Generate response
    if is_crisis:
        response = ("I'm concerned about what you've shared. Your safety is paramount. "
                   "Please reach out to a mental health professional or crisis hotline immediately. "
                   "In the US: 988 Suicide & Crisis Lifeline. You matter, and help is available.")
        response_type = 'crisis'
    else:
        response, response_type = AIResponseGenerator.generate(
            user_message, sentiment, keywords, recent_topics, user_mood
        )
    
    # Get exercise recommendation
    exercise_rec = AIResponseGenerator.recommend_exercise(keywords, user_mood)
    
    return {
        'response': response,
        'sentiment': sentiment,
        'keywords': keywords,
        'response_type': response_type,
        'is_crisis': is_crisis,
        'exercise_recommendation': exercise_rec,
        'context_summary': memory.get_context_summary()
    }
