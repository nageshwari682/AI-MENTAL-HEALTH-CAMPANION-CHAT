from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class UserProfile(models.Model):
    """Extended user profile with mental health tracking."""
    MOOD_CHOICES = [
        ('excellent', 'Excellent'),
        ('good', 'Good'),
        ('neutral', 'Neutral'),
        ('stressed', 'Stressed'),
        ('anxious', 'Anxious'),
        ('depressed', 'Depressed'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True, default='')
    mood = models.CharField(max_length=20, choices=MOOD_CHOICES, default='neutral')
    wellness_score = models.IntegerField(default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    last_mood_update = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} Profile"


class ConversationSession(models.Model):
    """Tracks conversation sessions for context awareness."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conversation_sessions')
    title = models.CharField(max_length=255, default='Conversation')
    summary = models.TextField(blank=True, default='')
    total_messages = models.IntegerField(default=0)
    primary_topic = models.CharField(max_length=100, blank=True, default='')
    mood_before = models.CharField(max_length=20, choices=UserProfile.MOOD_CHOICES, default='neutral')
    mood_after = models.CharField(max_length=20, choices=UserProfile.MOOD_CHOICES, default='neutral')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.user.username} - {self.title}"


class ChatMessage(models.Model):
    """Store chat conversations with rich context."""
    SENTIMENT_CHOICES = [
        ('positive', 'Positive'),
        ('neutral', 'Neutral'),
        ('negative', 'Negative'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages')
    session = models.ForeignKey(ConversationSession, on_delete=models.CASCADE, related_name='messages', null=True, blank=True)
    message = models.TextField()
    reply = models.TextField()
    
    # Sentiment and context tracking
    user_sentiment = models.CharField(max_length=20, choices=SENTIMENT_CHOICES, default='neutral')
    mood_before = models.CharField(max_length=20, choices=UserProfile.MOOD_CHOICES, default='neutral')
    mood_after = models.CharField(max_length=20, choices=UserProfile.MOOD_CHOICES, default='neutral')
    
    # AI metadata
    context_keywords = models.JSONField(default=list, blank=True)  # Keywords extracted from conversation
    response_type = models.CharField(max_length=50, default='empathetic')  # Type of response given
    helpful_rating = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)])
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Chat {self.id} - {self.user.username}"


class Exercise(models.Model):
    """Mindfulness and coping exercises."""
    CATEGORY_CHOICES = [
        ('breathing', 'Breathing'),
        ('meditation', 'Meditation'),
        ('coping', 'Coping Strategy'),
        ('journal', 'Journaling'),
    ]

    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]

    title = models.CharField(max_length=255)
    description = models.TextField()
    instructions = models.TextField(default='', blank=True)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    duration_minutes = models.IntegerField(default=5)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='easy')
    benefits = models.JSONField(default=list, blank=True)  # List of benefits
    best_for_mood = models.JSONField(default=list, blank=True)  # Recommended for moods
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class ExerciseProgress(models.Model):
    """Track user progress on exercises."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='exercise_progress')
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE)
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    rating = models.IntegerField(default=5, validators=[MinValueValidator(1), MaxValueValidator(5)])
    notes = models.TextField(blank=True, default='')
    mood_improvement = models.IntegerField(default=0, validators=[MinValueValidator(-100), MaxValueValidator(100)])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'exercise')

    def __str__(self):
        return f"{self.user.username} - {self.exercise.title}"


class MoodCheckIn(models.Model):
    """Daily mood tracking for analytics."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mood_checkins')
    mood = models.CharField(max_length=20, choices=UserProfile.MOOD_CHOICES)
    wellness_score = models.IntegerField(default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    note = models.TextField(blank=True, default='')
    triggers = models.JSONField(default=list, blank=True)  # What caused this mood
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.mood}"



class TriggerEntry(models.Model):
    """Record of an identified trigger and associated cognitive data."""
    TRIGGER_SOURCE_CHOICES = [
        ('external', 'External Event'),
        ('internal', 'Internal Thought'),
        ('sensory', 'Sensory Input'),
        ('memory', 'Memory/Flashback'),
        ('other', 'Other'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='triggers')
    title = models.CharField(max_length=255, blank=True, default='')
    description = models.TextField(blank=True, default='')
    trigger_type = models.CharField(max_length=50, choices=TRIGGER_SOURCE_CHOICES, default='external')
    context = models.JSONField(default=dict, blank=True)  # e.g. {location, people_present, time_of_day}
    intensity = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])
    automatic_thoughts_list = models.JSONField(default=list, blank=True)  # list of short thought strings
    emotions = models.JSONField(default=list, blank=True)  # list of emotions or emotion-intensity pairs
    coping_suggestion = models.TextField(blank=True, default='')
    related_exercise = models.ForeignKey(Exercise, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Trigger {self.id} - {self.user.username} - {self.title or self.trigger_type}"


class AutomaticThought(models.Model):
    """User-captured automatic thoughts, optionally linked to a trigger."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='automatic_thoughts')
    text = models.TextField()
    intensity = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])
    tags = models.JSONField(default=list, blank=True)  # optional tags or categories
    related_trigger = models.ForeignKey('TriggerEntry', on_delete=models.SET_NULL, null=True, blank=True, related_name='related_automatic_thoughts')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        t = (self.text[:50] + '...') if len(self.text) > 50 else self.text
        return f"AutomaticThought {self.id} - {self.user.username} - {t}"


class ChallengeThought(models.Model):
    """User-created challenge of an automatic thought (CBT technique)."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='challenge_thoughts')
    original_thought = models.ForeignKey(AutomaticThought, on_delete=models.SET_NULL, null=True, blank=True, related_name='challenges')
    original_text = models.TextField(blank=True, default='')
    distortions = models.JSONField(default=list, blank=True)
    evidence_for = models.TextField(blank=True, default='')
    evidence_against = models.TextField(blank=True, default='')
    alternative = models.TextField(blank=True, default='')
    new_intensity = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])
    notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        short = (self.original_text[:50] + '...') if len(self.original_text) > 50 else self.original_text
        return f"ChallengeThought {self.id} - {self.user.username} - {short}"

class MedicalEmergency(models.Model):
    """Log medical emergencies for user history and patterns."""
    SEVERITY_CHOICES = [
        ('critical', 'Critical - 911 Required'),
        ('high', 'High Priority - Urgent Care'),
        ('moderate', 'Moderate - Same Day'),
        ('minor', 'Minor - Information'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='medical_emergencies')
    description = models.TextField()
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    category = models.CharField(max_length=100)
    keywords = models.JSONField(default=list, blank=True)
    action_taken = models.CharField(max_length=255)
    first_aid_provided = models.BooleanField(default=False)
    emergency_services_called = models.BooleanField(default=False)
    outcome = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.severity} - {self.category}"


class MedicalConditionTracking(models.Model):
    """Track chronic medical conditions and ongoing health issues."""
    CONDITION_CHOICES = [
        ('diabetes', 'Diabetes'),
        ('hypertension', 'High Blood Pressure'),
        ('heart_disease', 'Heart Disease'),
        ('asthma', 'Asthma'),
        ('arthritis', 'Arthritis'),
        ('thyroid', 'Thyroid Disorder'),
        ('other', 'Other'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='medical_conditions')
    condition = models.CharField(max_length=50, choices=CONDITION_CHOICES)
    diagnosis_date = models.DateField()
    description = models.TextField()
    current_medications = models.JSONField(default=list, blank=True)
    allergies = models.JSONField(default=list, blank=True)
    last_checkup = models.DateField(null=True, blank=True)
    doctor_name = models.CharField(max_length=255, blank=True)
    doctor_contact = models.CharField(max_length=255, blank=True)


class ActivityRecord(models.Model):
    """Track user activities and engagement (simple activity log)."""
    ACTIVITY_CHOICES = [
        ('exercise', 'Exercise'),
        ('social', 'Social'),
        ('work', 'Work/Study'),
        ('hobby', 'Hobby'),
        ('selfcare', 'Self-care'),
        ('other', 'Other'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activity_records')
    activity_type = models.CharField(max_length=50, choices=ACTIVITY_CHOICES, default='other')
    title = models.CharField(max_length=255, blank=True, default='')
    duration_minutes = models.IntegerField(default=0)
    notes = models.TextField(blank=True, default='')
    mood_before = models.CharField(max_length=20, choices=UserProfile.MOOD_CHOICES, default='neutral')
    mood_after = models.CharField(max_length=20, choices=UserProfile.MOOD_CHOICES, default='neutral')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.activity_type} - {self.title or self.created_at.isoformat()}"


class FirstAidHistory(models.Model):
    """Track first aid guidance provided."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='first_aid_history')
    condition = models.CharField(max_length=100)
    first_aid_steps = models.JSONField(default=list)
    outcome = models.CharField(max_length=255, blank=True)
    helpful = models.BooleanField(default=False)
    notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - First Aid: {self.condition}"


class Goal(models.Model):
    """SMART Goals tracking model."""
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]
    STATUS_CHOICES = [
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('on_hold', 'On Hold'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='goals')
    title = models.CharField(max_length=200)
    description = models.TextField()
    smart_breakdown = models.JSONField(default=dict)  # {specific, measurable, achievable, relevant, timely}
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_started')
    progress = models.IntegerField(default=0)  # 0-100 percentage
    target_date = models.DateField(null=True, blank=True)
    category = models.CharField(max_length=50, blank=True)  # e.g., health, career, personal, relationships
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.title} ({self.status})"


class GuidedImagery(models.Model):
    """Guided imagery and mental visualizations."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='guided_imagery_sessions')
    title = models.CharField(max_length=200)
    description = models.TextField()
    scenario = models.TextField()  # The visualization scenario
    duration_minutes = models.IntegerField(default=10)
    difficulty = models.CharField(max_length=20, choices=[('beginner', 'Beginner'), ('intermediate', 'Intermediate'), ('advanced', 'Advanced')], default='beginner')
    focus_area = models.CharField(max_length=100)  # e.g., Relaxation, Confidence, Healing
    effectiveness_rating = models.IntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(10)])
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.title}"


class FaceYourFears(models.Model):
    """Gradual exposure techniques for anxiety."""
    EXPOSURE_LEVEL_CHOICES = [
        ('level1', 'Level 1 - Mild Exposure'),
        ('level2', 'Level 2 - Moderate Exposure'),
        ('level3', 'Level 3 - Intense Exposure'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='face_fears_exercises')
    fear_description = models.CharField(max_length=255)
    exposure_level = models.CharField(max_length=20, choices=EXPOSURE_LEVEL_CHOICES, default='level1')
    planned_exposure = models.TextField()  # What the user plans to do
    anxiety_before = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])
    anxiety_after = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])
    success = models.BooleanField(default=False)
    insights_gained = models.TextField(blank=True)
    next_exposure_plan = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.fear_description} ({self.exposure_level})"


class WorryExploration(models.Model):
    """Analyze and reframe worries."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='worry_explorations')
    worry_statement = models.TextField()
    worry_intensity = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])
    worry_category = models.CharField(max_length=100)  # e.g., Health, Work, Relationships, Finance
    root_cause = models.TextField(blank=True)
    realistic_assessment = models.TextField()  # What's realistic about this worry
    catastrophic_thinking = models.TextField(blank=True)  # What are you catastrophizing
    reframed_worry = models.TextField()  # More balanced perspective
    new_intensity = models.IntegerField(default=3, validators=[MinValueValidator(0), MaxValueValidator(10)])
    coping_strategies = models.JSONField(default=list, blank=True)  # List of coping strategies
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.worry_category}"


class ChallengeRules(models.Model):
    """Question rigid thinking patterns."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='challenge_rules')
    rigid_rule = models.TextField()  # e.g., "I must be perfect"
    impact_on_life = models.TextField()  # How this rule affects the user
    rule_strength = models.IntegerField(default=7, validators=[MinValueValidator(0), MaxValueValidator(10)])
    evidence_supporting = models.TextField(blank=True)
    evidence_against = models.TextField(blank=True)
    exceptions_to_rule = models.TextField(blank=True)  # Times when this rule didn't apply
    more_flexible_belief = models.TextField()  # A more balanced version
    flexibility_confidence = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        short_rule = (self.rigid_rule[:50] + '...') if len(self.rigid_rule) > 50 else self.rigid_rule
        return f"{self.user.username} - {short_rule}"


class Visualization(models.Model):
    """Positive mental rehearsal."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='visualizations')
    goal_or_situation = models.CharField(max_length=255)
    visualization_description = models.TextField()  # Detailed visualization
    duration_minutes = models.IntegerField(default=5)
    senses_engaged = models.JSONField(default=list)  # e.g., [sight, sound, touch, smell, taste]
    confidence_before = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])
    confidence_after = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])
    detailed_outcome = models.TextField(blank=True)  # What success looked like
    obstacles_anticipated = models.TextField(blank=True)
    coping_strategies = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.goal_or_situation}"


class WhatIfExercise(models.Model):
    """Problem-solving practice with what-if scenarios."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='whatif_exercises')
    scenario = models.TextField()  # The "what if" scenario
    likelihood_rating = models.IntegerField(default=3, validators=[MinValueValidator(0), MaxValueValidator(10)])  # How likely is this
    potential_problems = models.JSONField(default=list)  # List of problems that might arise
    solutions_brainstormed = models.JSONField(default=list)  # Brainstormed solutions
    best_solution = models.TextField()  # The most viable solution
    action_steps = models.JSONField(default=list)  # Step-by-step action plan
    confidence_in_plan = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])
    resources_needed = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        short_scenario = (self.scenario[:50] + '...') if len(self.scenario) > 50 else self.scenario
        return f"{self.user.username} - {short_scenario}"


class SelfManagement(models.Model):
    """Coping strategies for managing challenges and difficult situations."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='self_management')
    challenge_faced = models.TextField()  # Description of the challenge
    coping_strategies = models.JSONField(default=list)  # List of coping strategies used
    effectiveness = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])  # How effective (0-10)
    used = models.BooleanField(default=False)  # Whether strategy was used
    outcome = models.TextField(blank=True)  # Result of using the strategy
    confidence = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])  # Confidence in strategy
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        short_challenge = (self.challenge_faced[:50] + '...') if len(self.challenge_faced) > 50 else self.challenge_faced
        return f"{self.user.username} - {short_challenge}"


class SelfCompassion(models.Model):
    """Self-compassion and kindness practice for difficult emotions."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='self_compassion')
    situation = models.TextField()  # The difficult situation
    self_criticism_before = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])  # Self-criticism level before
    self_compassion_message = models.TextField()  # Compassionate message to yourself
    compassion_intensity = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])  # How compassionate (0-10)
    body_response = models.TextField(blank=True)  # Physical sensation/body response
    practice_type = models.CharField(max_length=50, choices=[
        ('breathing', 'Breathing Exercise'),
        ('affirmation', 'Compassionate Affirmation'),
        ('self_touch', 'Self-Touch'),
        ('visualization', 'Compassionate Visualization'),
        ('journaling', 'Compassionate Journaling'),
    ], default='affirmation')
    result_intensity = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])  # Feeling after practice
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        short_situation = (self.situation[:50] + '...') if len(self.situation) > 50 else self.situation
        return f"{self.user.username} - {short_situation}"


class PositiveSelfTalk(models.Model):
    """Developing supportive inner dialogue and positive self-talk."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='positive_self_talk')
    negative_thought = models.TextField()  # The negative thought
    negative_intensity = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])  # Intensity of negative thought (0-10)
    positive_replacement = models.TextField()  # Positive replacement thought
    positive_intensity = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])  # Intensity of positive thought (0-10)
    belief_confidence = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])  # How much you believe it
    context = models.CharField(max_length=100, blank=True)  # Situation context
    practice_frequency = models.CharField(max_length=50, choices=[
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('as_needed', 'As Needed'),
        ('multiple_daily', 'Multiple Times Daily'),
    ], default='as_needed')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        short_thought = (self.negative_thought[:50] + '...') if len(self.negative_thought) > 50 else self.negative_thought
        return f"{self.user.username} - {short_thought}"


class RecoveryPlan(models.Model):
    """Action plan for recovery from setbacks."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recovery_plans')
    setback_description = models.TextField()  # What happened
    emotional_state = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])  # Emotional intensity (0-10)
    triggers = models.JSONField(default=list)  # List of triggers that led to setback
    coping_actions = models.JSONField(default=list)  # List of coping actions to take
    support_contacts = models.JSONField(default=list)  # List of people/resources to contact
    next_steps = models.JSONField(default=list)  # Next steps to move forward
    confidence = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(10)])  # Confidence in recovery
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        short_description = (self.setback_description[:50] + '...') if len(self.setback_description) > 50 else self.setback_description
        return f"{self.user.username} - {short_description}"


class Mood(models.Model):
    """Mental health mood categories with descriptions."""
    MOOD_TYPES = [
        ('excellent', 'Excellent'),
        ('good', 'Good'),
        ('neutral', 'Neutral'),
        ('stressed', 'Stressed'),
        ('anxious', 'Anxious'),
        ('depressed', 'Depressed'),
    ]

    mood_type = models.CharField(max_length=20, choices=MOOD_TYPES, unique=True)
    display_name = models.CharField(max_length=50)
    emoji = models.CharField(max_length=10, default='😊')
    color = models.CharField(max_length=7, default='#4CAF50')  # Hex color code
    description = models.TextField()
    tips = models.JSONField(default=list)  # List of tips for this mood
    recommended_activities = models.JSONField(default=list)  # Recommended activities
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['mood_type']
        verbose_name_plural = "Moods"

    def __str__(self):
        return self.display_name


class MoodContent(models.Model):
    """Mental health content related to specific moods."""
    CONTENT_TYPES = [
        ('article', 'Article'),
        ('video', 'Video'),
        ('exercise', 'Exercise'),
        ('meditation', 'Meditation'),
        ('music', 'Music'),
        ('book', 'Book'),
        ('podcast', 'Podcast'),
        ('affirmation', 'Affirmation'),
    ]

    mood = models.ForeignKey(Mood, on_delete=models.CASCADE, related_name='contents')
    title = models.CharField(max_length=255)
    description = models.TextField()
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES)
    url = models.URLField(blank=True, null=True)  # Link to external resource
    duration_minutes = models.IntegerField(blank=True, null=True)  # Duration in minutes
    difficulty = models.CharField(max_length=20, choices=[('easy', 'Easy'), ('medium', 'Medium'), ('hard', 'Hard')], default='easy')
    author = models.CharField(max_length=255, blank=True)
    image_url = models.URLField(blank=True, null=True)
    tags = models.JSONField(default=list)  # List of tags (meditation, breathing, yoga, etc.)
    is_featured = models.BooleanField(default=False)
    order = models.IntegerField(default=0)  # For ordering content
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['mood', '-is_featured', 'order', '-created_at']
        verbose_name_plural = "Mood Contents"

    def __str__(self):
        return f"{self.mood.display_name} - {self.title}"


# --- Dual Chat / Resources Models ---
class DualChatSession(models.Model):
    """Session object for dual-purpose chatbot (medical + mental)."""
    SESSION_TYPES = [('medical', 'Medical'), ('mental_health', 'Mental Health'), ('mixed', 'Mixed')]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='dual_chat_sessions')
    title = models.CharField(max_length=255, blank=True, default='Dual Chat Session')
    session_type = models.CharField(max_length=20, choices=SESSION_TYPES, default='mixed')
    is_active = models.BooleanField(default=True)
    total_messages = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.user.username} - {self.title} ({self.session_type})"


class DualChatMessage(models.Model):
    """Messages for dual chatbot with metadata and emergency flags."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='dual_messages')
    session = models.ForeignKey(DualChatSession, on_delete=models.CASCADE, related_name='messages', null=True, blank=True)
    direction = models.CharField(max_length=10, choices=[('in', 'Inbound'), ('out', 'Outbound')], default='in')
    message = models.TextField()
    reply = models.TextField(blank=True, default='')
    is_emergency = models.BooleanField(default=False)
    requires_911 = models.BooleanField(default=False)
    ai_source = models.CharField(max_length=50, default='rules')  # 'openai' or 'rules'
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"DualChatMessage {self.id} - {self.user.username}"


class MedicalSymptom(models.Model):
    """Catalog of medical symptoms to support structured symptom analysis."""
    SEVERITY_CHOICES = [('mild', 'Mild'), ('moderate', 'Moderate'), ('severe', 'Severe'), ('critical', 'Critical')]

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    typical_severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='mild')
    keywords = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.typical_severity})"


class MentalHealthResource(models.Model):
    """Links and details for mental health resources (crisis lines, apps, articles)."""
    RESOURCE_TYPES = [('crisis', 'Crisis'), ('self_help', 'Self Help'), ('professional', 'Professional'), ('app', 'App'), ('article', 'Article')]

    title = models.CharField(max_length=255)
    resource_type = models.CharField(max_length=30, choices=RESOURCE_TYPES, default='self_help')
    description = models.TextField(blank=True)
    url = models.URLField(blank=True, null=True)
    contact = models.CharField(max_length=255, blank=True)
    tags = models.JSONField(default=list, blank=True)
    is_public = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.resource_type}"


class MicroLesson(models.Model):
    """Bite-sized learning topics for quick mental wellness boosts."""
    CATEGORY_CHOICES = [
        ('emotional', 'Emotional'),
        ('motivational', 'Motivational'),
        ('wellbeing', 'Wellbeing'),
        ('coping', 'Coping Skills'),
    ]

    title = models.CharField(max_length=255)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    icon = models.CharField(max_length=10, default='📚')
    duration_minutes = models.IntegerField(default=3, validators=[MinValueValidator(1), MaxValueValidator(30)])
    description = models.TextField()
    key_concepts = models.JSONField(default=list, help_text="List of key concepts to learn")
    practical_exercises = models.JSONField(default=list, help_text="List of actionable practices")
    content = models.TextField(help_text="Detailed lesson content")
    order = models.IntegerField(default=0, help_text="Display order")
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'created_at']
        verbose_name = "Micro Lesson"
        verbose_name_plural = "Micro Lessons"

    def __str__(self):
        return f"{self.title} ({self.category})"


class UserMicroLessonProgress(models.Model):
    """Tracks user progress through micro lessons."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='micro_lesson_progress')
    lesson = models.ForeignKey(MicroLesson, on_delete=models.CASCADE)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    time_spent_seconds = models.IntegerField(default=0, help_text="Time user spent on lesson")
    started_at = models.DateTimeField(auto_now_add=True)
    last_accessed = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'lesson')
        verbose_name = "User Micro Lesson Progress"
        verbose_name_plural = "User Micro Lesson Progresses"

    def __str__(self):
        return f"{self.user.username} - {self.lesson.title}"


# ========================================================================
# GEMINI AI CHATBOT MODELS
# ========================================================================

class ChatSession(models.Model):
    """Stores AI chatbot conversation sessions."""
    id = models.CharField(max_length=36, primary_key=True, default='')
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True, db_index=True)
    message_count = models.IntegerField(default=0)
    is_archived = models.BooleanField(default=False)
    ip_address = models.GenericIPAddressField()

    class Meta:
        ordering = ['-updated_at']
        verbose_name = "Chat Session"
        verbose_name_plural = "Chat Sessions"
        indexes = [
            models.Index(fields=['created_at']),
            models.Index(fields=['updated_at']),
            models.Index(fields=['ip_address']),
        ]

    def __str__(self):
        return f"Chat Session {self.id[:8]} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"


class ConversationHistory(models.Model):
    """Stores individual messages in chatbot conversations."""
    id = models.AutoField(primary_key=True)
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages', db_index=True)
    user_message = models.TextField()
    bot_response = models.TextField()
    tokens_used = models.IntegerField(default=0)
    model_name = models.CharField(max_length=50, default='gemini-2.5-flash')
    is_error = models.BooleanField(default=False)
    error_message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['created_at']
        verbose_name = "Conversation History"
        verbose_name_plural = "Conversation Histories"
        indexes = [
            models.Index(fields=['session', 'created_at']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        preview = self.user_message[:50]
        return f"{preview}... ({self.created_at.strftime('%Y-%m-%d %H:%M')})"
