from django.core.management.base import BaseCommand
from health.models import MicroLesson


class Command(BaseCommand):
    help = 'Populate micro lessons data into the database'

    def handle(self, *args, **options):
        lessons_data = [
            {
                'title': 'Emotional Intelligence 101',
                'category': 'emotional',
                'icon': '🧠',
                'duration_minutes': 3,
                'description': 'Understand your emotions better and develop the skills to manage them effectively.',
                'key_concepts': [
                    'Recognize emotions as signals',
                    'Differentiate between feeling and action',
                    'Practice: Name 3 emotions you felt today'
                ],
                'practical_exercises': [
                    'Emotion naming exercise',
                    'Feeling vs. action reflection',
                    'Daily emotion journal'
                ],
                'content': '''
                <h3>What is Emotional Intelligence?</h3>
                <p>Emotional intelligence (EI) is the ability to recognize, understand, and manage your own emotions and the emotions of others. It's a fundamental skill for mental health and well-being.</p>
                
                <h3>Key Concepts:</h3>
                <ul>
                    <li><strong>Self-Awareness:</strong> Recognize your emotions as they arise</li>
                    <li><strong>Self-Regulation:</strong> Manage your emotional responses</li>
                    <li><strong>Empathy:</strong> Understand others' emotions</li>
                    <li><strong>Social Skills:</strong> Navigate relationships effectively</li>
                </ul>
                
                <h3>Exercise:</h3>
                <p>Take a moment to identify 3 emotions you've felt today. For each emotion, note:</p>
                <ul>
                    <li>What triggered the emotion?</li>
                    <li>How did your body feel?</li>
                    <li>How did you respond?</li>
                </ul>
                ''',
                'order': 1,
            },
            {
                'title': 'Start Your Day Strong',
                'category': 'motivational',
                'icon': '🌅',
                'duration_minutes': 2,
                'description': 'A quick morning motivation boost to set a positive tone for your entire day.',
                'key_concepts': [
                    'Take 3 deep breaths',
                    'Set one intention',
                    'Affirmation: "I am capable and strong"'
                ],
                'practical_exercises': [
                    'Morning breathing ritual',
                    'Intention setting',
                    'Self-affirmation practice'
                ],
                'content': '''
                <h3>Morning Motivation Ritual</h3>
                <p>Starting your day with intention and positivity sets the tone for everything that follows. This quick ritual takes just 2 minutes.</p>
                
                <h3>Step-by-Step:</h3>
                <ol>
                    <li><strong>Take 3 Deep Breaths:</strong> Breathe in for 4 counts, hold for 4, exhale for 4</li>
                    <li><strong>Set Your Intention:</strong> What is one thing you want to accomplish today?</li>
                    <li><strong>Affirm Yourself:</strong> Say "I am capable and strong" with conviction</li>
                </ol>
                
                <h3>Why It Works:</h3>
                <p>This practice activates your parasympathetic nervous system, reduces anxiety, and puts you in a growth mindset.</p>
                ''',
                'order': 2,
            },
            {
                'title': 'Quick Stress Release',
                'category': 'wellbeing',
                'icon': '💆',
                'duration_minutes': 4,
                'description': 'Learn fast, science-backed techniques to release stress instantly.',
                'key_concepts': [
                    'Progressive muscle relaxation',
                    'Box breathing (4-4-4-4)',
                    'Try one technique now'
                ],
                'practical_exercises': [
                    'Progressive muscle relaxation',
                    'Box breathing exercise',
                    'Tension release practice'
                ],
                'content': '''
                <h3>Stress Relief Techniques</h3>
                <p>When stress hits, these techniques can provide immediate relief.</p>
                
                <h3>Progressive Muscle Relaxation (2 minutes):</h3>
                <ol>
                    <li>Tense your toes for 5 seconds, then release</li>
                    <li>Move up through your legs, abs, chest, arms, and face</li>
                    <li>Feel the relaxation spread through your body</li>
                </ol>
                
                <h3>Box Breathing (1 minute):</h3>
                <ol>
                    <li>Inhale for 4 counts</li>
                    <li>Hold for 4 counts</li>
                    <li>Exhale for 4 counts</li>
                    <li>Hold for 4 counts</li>
                    <li>Repeat 4 times</li>
                </ol>
                ''',
                'order': 3,
            },
            {
                'title': 'Self-Care Essentials',
                'category': 'wellbeing',
                'icon': '✨',
                'duration_minutes': 3,
                'description': 'Discover simple self-care practices you can incorporate into your daily routine.',
                'key_concepts': [
                    'Quality sleep hygiene',
                    'Nourishing meals',
                    'Movement and rest balance'
                ],
                'practical_exercises': [
                    'Sleep hygiene checklist',
                    'Meal planning',
                    'Exercise routine design'
                ],
                'content': '''
                <h3>Essential Self-Care Practices</h3>
                <p>Self-care isn't selfish—it's necessary. These fundamentals support your mental and physical health.</p>
                
                <h3>Sleep Hygiene:</h3>
                <ul>
                    <li>Aim for 7-9 hours per night</li>
                    <li>Keep your bedroom cool and dark</li>
                    <li>Avoid screens 1 hour before bed</li>
                    <li>Maintain a consistent sleep schedule</li>
                </ul>
                
                <h3>Nutrition:</h3>
                <ul>
                    <li>Eat regular, balanced meals</li>
                    <li>Stay hydrated (8-10 glasses of water daily)</li>
                    <li>Limit caffeine and sugar</li>
                    <li>Include mood-boosting foods (omega-3s, fruits, vegetables)</li>
                </ul>
                
                <h3>Movement:</h3>
                <ul>
                    <li>30 minutes of moderate exercise, 5 days per week</li>
                    <li>Include stretching and relaxation</li>
                </ul>
                ''',
                'order': 4,
            },
            {
                'title': 'Anxiety Coping Toolkit',
                'category': 'coping',
                'icon': '🎯',
                'duration_minutes': 5,
                'description': 'Build your personal toolkit of evidence-based strategies for managing anxiety.',
                'key_concepts': [
                    'Grounding techniques (5-4-3-2-1)',
                    'Breathing exercises',
                    'Create your personal safety plan'
                ],
                'practical_exercises': [
                    '5-4-3-2-1 grounding technique',
                    'Breathing pattern practice',
                    'Safety plan development'
                ],
                'content': '''
                <h3>Anxiety Management Toolkit</h3>
                <p>Anxiety is manageable. Here are evidence-based techniques to help you regain control.</p>
                
                <h3>5-4-3-2-1 Grounding Technique:</h3>
                <p>When anxious, engage your senses:</p>
                <ul>
                    <li><strong>5 Things You See:</strong> Name 5 objects around you</li>
                    <li><strong>4 Things You Feel:</strong> Touch 4 textures and describe them</li>
                    <li><strong>3 Things You Hear:</strong> Identify 3 sounds</li>
                    <li><strong>2 Things You Smell:</strong> Notice 2 scents</li>
                    <li><strong>1 Thing You Taste:</strong> Be aware of 1 taste</li>
                </ul>
                
                <h3>Breathing for Anxiety:</h3>
                <ul>
                    <li>Slow, deep breathing calms your nervous system</li>
                    <li>4-7-8 breathing: Inhale (4), Hold (7), Exhale (8)</li>
                    <li>Practice this 4 times when anxiety strikes</li>
                </ul>
                
                <h3>Create Your Safety Plan:</h3>
                <ul>
                    <li>List 3 trusted people you can call</li>
                    <li>Identify 5 coping strategies that work for you</li>
                    <li>Keep it accessible for moments of crisis</li>
                </ul>
                ''',
                'order': 5,
            },
            {
                'title': 'Power of Gratitude',
                'category': 'motivational',
                'icon': '🙏',
                'duration_minutes': 3,
                'description': 'Transform your mindset through daily gratitude practices and positive reflection.',
                'key_concepts': [
                    'List 3 things you\'re grateful for',
                    'Notice small positive moments',
                    'Share gratitude with someone'
                ],
                'practical_exercises': [
                    'Gratitude journaling',
                    'Positive moment awareness',
                    'Gratitude sharing'
                ],
                'content': '''
                <h3>The Transformative Power of Gratitude</h3>
                <p>Research shows gratitude rewires your brain for happiness and resilience. It shifts focus from what's wrong to what's right.</p>
                
                <h3>Daily Gratitude Practice:</h3>
                <ol>
                    <li><strong>Morning:</strong> List 3 things you're grateful for</li>
                    <li><strong>Throughout Day:</strong> Notice small positive moments</li>
                    <li><strong>Evening:</strong> Reflect on what went well</li>
                </ol>
                
                <h3>Why Gratitude Works:</h3>
                <ul>
                    <li>Increases dopamine and serotonin (happy chemicals)</li>
                    <li>Reduces anxiety and depression</li>
                    <li>Improves sleep quality</li>
                    <li>Strengthens relationships</li>
                    <li>Builds resilience</li>
                </ul>
                
                <h3>Today's Challenge:</h3>
                <p>Share one thing you're grateful for with someone you care about.</p>
                ''',
                'order': 6,
            },
            {
                'title': 'Setting Healthy Boundaries',
                'category': 'coping',
                'icon': '🚧',
                'duration_minutes': 4,
                'description': 'Learn how to establish and maintain healthy boundaries in all relationships.',
                'key_concepts': [
                    'Identify your values',
                    'Communicate clearly',
                    'Practice saying "no" with kindness'
                ],
                'practical_exercises': [
                    'Values identification',
                    'Boundary communication',
                    'Assertiveness practice'
                ],
                'content': '''
                <h3>Healthy Boundaries Save Your Mental Health</h3>
                <p>Boundaries are not walls—they're guidelines for how you want to be treated. They're acts of self-love and respect.</p>
                
                <h3>Step 1: Identify Your Values</h3>
                <ul>
                    <li>What matters most to you?</li>
                    <li>What behaviors are you willing/unwilling to tolerate?</li>
                    <li>What do you need to feel safe and respected?</li>
                </ul>
                
                <h3>Step 2: Communicate Clearly</h3>
                <ul>
                    <li>"I appreciate you, and I need to..." (be specific)</li>
                    <li>"This doesn't work for me because..." (explain impact)</li>
                    <li>"Going forward, I'd like..." (state boundary clearly)</li>
                </ul>
                
                <h3>Step 3: Saying "No" With Kindness</h3>
                <ul>
                    <li>You don't need to over-explain or apologize</li>
                    <li>A simple "No, that doesn't work for me" is sufficient</li>
                    <li>Respect yourself as much as you respect others</li>
                </ul>
                ''',
                'order': 7,
            },
            {
                'title': 'Resilience Building',
                'category': 'motivational',
                'icon': '💪',
                'duration_minutes': 4,
                'description': 'Develop mental strength to bounce back from challenges and setbacks.',
                'key_concepts': [
                    'Growth mindset',
                    'Seek support',
                    'Celebrate small wins'
                ],
                'practical_exercises': [
                    'Growth mindset reflection',
                    'Support network building',
                    'Win journaling'
                ],
                'content': '''
                <h3>Building Resilience: Your Superpower</h3>
                <p>Resilience isn't about never falling—it's about bouncing back stronger. It's a skill you can develop.</p>
                
                <h3>Growth Mindset:</h3>
                <ul>
                    <li>View challenges as opportunities to learn</li>
                    <li>"I can't do this yet" vs. "I can't do this"</li>
                    <li>Failure is feedback, not a reflection of your worth</li>
                    <li>Embrace the learning process</li>
                </ul>
                
                <h3>Build Your Support Network:</h3>
                <ul>
                    <li>Identify 3-5 people you can lean on</li>
                    <li>Cultivate relationships proactively</li>
                    <li>Be willing to ask for help</li>
                    <li>Offer support to others (mutual healing)</li>
                </ul>
                
                <h3>Celebrate Wins (Big & Small):</h3>
                <ul>
                    <li>Got out of bed today? Win!</li>
                    <li>Had a difficult conversation? Win!</li>
                    <li>Set a boundary? Win!</li>
                    <li>Every step forward counts</li>
                </ul>
                ''',
                'order': 8,
            },
            {
                'title': 'Better Sleep Habits',
                'category': 'wellbeing',
                'icon': '😴',
                'duration_minutes': 3,
                'description': 'Transform your sleep quality with evidence-based sleep hygiene techniques.',
                'key_concepts': [
                    'Consistent sleep schedule',
                    'Limit screens 1 hour before bed',
                    'Create a relaxing bedtime routine'
                ],
                'practical_exercises': [
                    'Sleep schedule establishment',
                    'Screen-free wind-down',
                    'Bedtime routine design'
                ],
                'content': '''
                <h3>Sleep Hygiene: The Foundation of Mental Health</h3>
                <p>Sleep is not a luxury—it's essential. Poor sleep damages mental health. Great sleep heals it.</p>
                
                <h3>The Sleep Hygiene Checklist:</h3>
                <ul>
                    <li>✓ Keep your bedroom cool (65-68°F / 18-20°C)</li>
                    <li>✓ Keep it dark (use blackout curtains)</li>
                    <li>✓ Keep it quiet (white noise if needed)</li>
                    <li>✓ Consistent bedtime and wake time (even weekends)</li>
                    <li>✓ No screens 1-2 hours before bed</li>
                    <li>✓ No caffeine after 2 PM</li>
                    <li>✓ Exercise, but not close to bedtime</li>
                </ul>
                
                <h3>Bedtime Routine (30 minutes):</h3>
                <ol>
                    <li>Put phone away</li>
                    <li>Dim lights (activate melatonin)</li>
                    <li>Take a warm bath or shower</li>
                    <li>Read something relaxing or journal</li>
                    <li>Practice breathing or meditation</li>
                </ol>
                ''',
                'order': 9,
            },
            {
                'title': 'Mindfulness for Beginners',
                'category': 'emotional',
                'icon': '🧘',
                'duration_minutes': 4,
                'description': 'Start your mindfulness journey with simple, practical techniques you can use daily.',
                'key_concepts': [
                    'Focus on the present moment',
                    'Non-judgmental awareness',
                    'Try a 1-minute mindfulness break'
                ],
                'practical_exercises': [
                    'Present moment awareness',
                    'Non-judgmental observation',
                    'Brief meditation practice'
                ],
                'content': '''
                <h3>Mindfulness: Being Present</h3>
                <p>Mindfulness is simply paying attention to the present moment without judgment. It's easier than you think.</p>
                
                <h3>What Mindfulness Is NOT:</h3>
                <ul>
                    <li>Not clearing your mind (that's impossible)</li>
                    <li>Not meditation (though they're related)</li>
                    <li>Not spiritual or religious</li>
                    <li>Not complicated</li>
                </ul>
                
                <h3>What Mindfulness IS:</h3>
                <ul>
                    <li>Noticing what's happening right now</li>
                    <li>Accepting thoughts and feelings without judgment</li>
                    <li>A simple, practical skill</li>
                    <li>Accessible to everyone</li>
                </ul>
                
                <h3>1-Minute Mindfulness Break:</h3>
                <ol>
                    <li>Sit comfortably</li>
                    <li>Notice 5 things you can see</li>
                    <li>Notice 4 things you can feel</li>
                    <li>Notice 3 things you can hear</li>
                    <li>Notice 2 things you can smell</li>
                    <li>Notice 1 thing you can taste</li>
                </ol>
                
                <h3>That's mindfulness!</h3>
                ''',
                'order': 10,
            },
            {
                'title': 'Building Social Bonds',
                'category': 'wellbeing',
                'icon': '🤝',
                'duration_minutes': 3,
                'description': 'Strengthen your connections and build meaningful relationships for better mental health.',
                'key_concepts': [
                    'Reach out to a friend',
                    'Join a community',
                    'Practice active listening'
                ],
                'practical_exercises': [
                    'Connection reaching out',
                    'Community involvement',
                    'Active listening practice'
                ],
                'content': '''
                <h3>The Healing Power of Connection</h3>
                <p>We are social beings. Strong relationships are one of the best predictors of mental and physical health.</p>
                
                <h3>Connection Ideas:</h3>
                <ul>
                    <li><strong>Reach Out:</strong> Text or call someone you care about today</li>
                    <li><strong>Be Present:</strong> Put away distractions when with others</li>
                    <li><strong>Join Groups:</strong> Find communities around your interests</li>
                    <li><strong>Volunteer:</strong> Help others and build meaningful connections</li>
                    <li><strong>Be Authentic:</strong> Show up as your real self</li>
                </ul>
                
                <h3>Active Listening (The Connection Superpower):</h3>
                <ol>
                    <li>Put your phone away</li>
                    <li>Make eye contact</li>
                    <li>Listen to understand, not to respond</li>
                    <li>Ask follow-up questions</li>
                    <li>Validate their feelings</li>
                    <li>Avoid giving unsolicited advice</li>
                </ol>
                
                <h3>Today's Challenge:</h3>
                <p>Have one conversation with active listening. Notice how the connection deepens.</p>
                ''',
                'order': 11,
            },
            {
                'title': 'Self-Compassion Practice',
                'category': 'emotional',
                'icon': '❤️',
                'duration_minutes': 4,
                'description': 'Learn to treat yourself with the same kindness you\'d offer a good friend.',
                'key_concepts': [
                    'Acknowledge struggle as human',
                    'Use kind self-talk',
                    'Practice the self-compassion break'
                ],
                'practical_exercises': [
                    'Compassionate self-talk',
                    'Struggle acknowledgment',
                    'Self-compassion break technique'
                ],
                'content': '''
                <h3>Self-Compassion: Your Inner Best Friend</h3>
                <p>You would comfort a hurting friend with kindness. Why not do the same for yourself?</p>
                
                <h3>The Three Pillars of Self-Compassion:</h3>
                <ol>
                    <li><strong>Acknowledge Struggle:</strong> "This is hard right now" (it's human to struggle)</li>
                    <li><strong>Common Humanity:</strong> "Others struggle too" (you're not alone)</li>
                    <li><strong>Kind Action:</strong> "What do I need?" (offer yourself support)</li>
                </ol>
                
                <h3>Transforming Self-Criticism:</h3>
                <table>
                    <tr>
                        <td><strong>Self-Criticism:</strong></td>
                        <td><strong>Self-Compassion:</strong></td>
                    </tr>
                    <tr>
                        <td>"I'm such a failure"</td>
                        <td>"I'm struggling. How can I support myself?"</td>
                    </tr>
                    <tr>
                        <td>"I always mess up"</td>
                        <td>"I'm learning. Everyone makes mistakes."</td>
                    </tr>
                    <tr>
                        <td>"Nobody likes me"</td>
                        <td>"I'm worthy of love and belonging."</td>
                    </tr>
                </table>
                
                <h3>Self-Compassion Break (2 minutes):</h3>
                <ol>
                    <li>Acknowledge: "This is a moment of suffering"</li>
                    <li>Normalize: "Suffering is part of life"</li>
                    <li>Soothe: Place hand on heart, breathe deeply, speak kindly to yourself</li>
                </ol>
                ''',
                'order': 12,
            }
        ]

        for lesson_data in lessons_data:
            lesson, created = MicroLesson.objects.update_or_create(
                title=lesson_data['title'],
                defaults=lesson_data
            )
            status = 'Created' if created else 'Updated'
            self.stdout.write(
                self.style.SUCCESS(f'{status}: {lesson.title}')
            )

        self.stdout.write(
            self.style.SUCCESS('Successfully populated micro lessons database!')
        )
