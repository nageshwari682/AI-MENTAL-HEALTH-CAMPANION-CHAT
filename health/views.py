from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from functools import wraps
import json
from datetime import datetime
import uuid
import os
from django.core.cache import cache

from .models import UserProfile, ChatMessage, Exercise, ExerciseProgress, ConversationSession, MoodCheckIn, TriggerEntry, AutomaticThought, ChallengeThought, Goal, GuidedImagery, FaceYourFears, WorryExploration, ChallengeRules, Visualization, WhatIfExercise, SelfManagement, SelfCompassion, PositiveSelfTalk, RecoveryPlan, ActivityRecord, Mood, MoodContent, MicroLesson, UserMicroLessonProgress
from .ai_engine import process_user_message
from .models import ChatSession, ConversationHistory
from django.contrib.auth.decorators import login_required
from django.db import models
from django.db.models import Avg


# === Authentication helpers ===
def require_login(view_func):
    """Decorator to require user to be authenticated."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Authentication required.'}, status=401)
        return view_func(request, *args, **kwargs)
    return wrapper


# === Serializers (convert models to JSON) ===
def serialize_user(user):
    """Convert User object to JSON-serializable dict."""
    profile = getattr(user, 'profile', None)
    return {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'profile': {
            'bio': profile.bio if profile else '',
            'mood': profile.mood if profile else 'neutral',
            'wellness_score': profile.wellness_score if profile else 50,
        }
    }


def serialize_message(msg):
	"""Convert ChatMessage object to JSON-serializable dict."""
	return {
		'id': msg.id,
		'message': msg.message,
		'reply': msg.reply,
		'mood_before': msg.mood_before,
		'mood_after': msg.mood_after,
		'user_sentiment': msg.user_sentiment,
		'context_keywords': msg.context_keywords,
		'response_type': msg.response_type,
		'helpful_rating': msg.helpful_rating,
		'created_at': msg.created_at.isoformat(),
	}
def serialize_exercise(exc):
    """Convert Exercise object to JSON-serializable dict."""
    return {
        'id': exc.id,
        'title': exc.title,
        'description': exc.description,
        'category': exc.category,
        'duration_minutes': exc.duration_minutes,
        'difficulty': exc.difficulty,
    }


def serialize_automatic_thought(at):
	return {
		'id': at.id,
		'text': at.text,
		'intensity': at.intensity,
		'tags': at.tags,
		'related_trigger_id': at.related_trigger.id if at.related_trigger else None,
		'created_at': at.created_at.isoformat(),
	}



# --- Template renderers (unchanged routes) ---
def home(request):
	return render(request, 'home.html')


def login(request):
	return render(request, 'login.html')


def exercises_(request):
	return render(request, 'exercises.html')


def identify_trigger_page(request):
	"""Render the Identify Trigger page."""
	return render(request, 'identify_trigger.html')


def get_client_ip(request):
	xff = request.META.get('HTTP_X_FORWARDED_FOR')
	if xff:
		return xff.split(',')[0].strip()
	return request.META.get('REMOTE_ADDR') or '0.0.0.0'

def rate_limit(key_prefix: str, limit: int = 10, period: int = 60):
	"""Simple IP-based rate limiting decorator using Django cache.

	- `limit` requests per `period` seconds per IP
	"""
	def decorator(view_func):
		def _wrapped(request, *args, **kwargs):
			ip = get_client_ip(request)
			cache_key = f"rl:{key_prefix}:{ip}"
			try:
				current = cache.get(cache_key, 0)
				if current >= limit:
					return JsonResponse({'success': False, 'error': 'Rate limit exceeded'}, status=429)
				cache.incr(cache_key)
			except ValueError:
				# If key doesn't exist, set with timeout
				cache.set(cache_key, 1, timeout=period)
			except Exception:
				# If cache isn't configured, allow through but log
				pass
			return view_func(request, *args, **kwargs)
		return _wrapped
	return decorator

def chat_page(request):
	"""Render the chatbot HTML page."""
	return render(request, 'chatbot/index.html')

@csrf_exempt
@require_http_methods(['POST'])
@rate_limit('new_session', limit=5, period=60)
def new_session_view(request):
	"""Create a new ChatSession and return its ID."""
	try:
		sid = str(uuid.uuid4())
		ip = get_client_ip(request)
		session = ChatSession(id=sid, ip_address=ip)
		session.save()
		return JsonResponse({'success': True, 'session_id': sid})
	except Exception as e:
		return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
@require_http_methods(['GET'])
def chat_history_view(request, session_id: str):
	try:
		messages = []
		qs = ConversationHistory.objects.filter(session__id=session_id).order_by('created_at')
		for m in qs:
			messages.append({
				'user_message': m.user_message,
				'bot_response': m.bot_response,
				'is_error': m.is_error,
				'error_message': m.error_message,
				'tokens_used': m.tokens_used,
				'created_at': m.created_at.isoformat(),
			})
		return JsonResponse({'success': True, 'messages': messages})
	except Exception as e:
		return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
@require_http_methods(['DELETE'])
def clear_session_view(request, session_id: str):
	try:
		qs = ConversationHistory.objects.filter(session__id=session_id)
		deleted = qs.count()
		qs.delete()
		try:
			session = ChatSession.objects.get(id=session_id)
			session.is_archived = True
			session.save()
		except ChatSession.DoesNotExist:
			pass
		return JsonResponse({'success': True, 'deleted': deleted})
	except Exception as e:
		return JsonResponse({'success': False, 'error': str(e)}, status=500)


def automatic_thoughts_page(request):
	"""Render the Automatic Thoughts page."""
	return render(request, 'automatic_thoughts.html')


def challenge_thoughts_page(request):
	"""Render the Challenge Thoughts page."""
	return render(request, 'challenge_thoughts.html')


def worry_patterns(request):
    """Render the Worry Patterns CBT exercise page."""
    return render(request, 'worry_patterns.html')


def mixed_up_thoughts(request):
	"""Render the Mixed-Up Thoughts cognitive distortions page."""
	return render(request, 'mixed_up_thoughts.html')


def identify_thoughts(request):
	"""Render the Identify Thoughts (belief-based thinking) page."""
	return render(request, 'identify_thoughts.html')


def cognitive_model(request):
	"""Render the Cognitive Model (CBT chain visualization) page."""
	return render(request, 'cognitive_model.html')


def unhelpful_beliefs(request):
	"""Render the Unhelpful Beliefs Record tracking page."""
	return render(request, 'unhelpful_beliefs.html')


def exploring_core_beliefs(request):
	"""Render the Exploring Core Beliefs page."""
	return render(request, 'exploring_core_beliefs.html')


def how_you_feel(request):
	"""Render the How You Feel / Mood tracker page."""
	return render(request, 'how_you_feel.html')


def mood_record(request):
	"""Render the Mood Record detailed page."""
	return render(request, 'mood_record.html')


def activity_record(request):
	"""Render the Activity Record page."""
	return render(request, 'activity_record.html')


# Note: The standalone pages for Worried About and cognitive-distortion subpages were removed during revert.


def lessons(request):
	return render(request, 'lessons.html')


def video_guide(request):
	"""Render the Video Guide template with YouTube videos."""
	return render(request, 'video_guide.html')


def audio_guide(request):
	"""Render the Audio Guide template with streaming audio."""
	return render(request, 'audio_guide.html')


def micro_lessons(request):
	"""Render the Micro Lessons template with bite-sized learning topics."""
	lessons = MicroLesson.objects.filter(is_published=True).order_by('order')
	
	# Get user's progress if authenticated
	user_progress = {}
	if request.user.is_authenticated:
		progress_queryset = UserMicroLessonProgress.objects.filter(user=request.user)
		user_progress = {p.lesson_id: p for p in progress_queryset}
	
	# Add progress info to lessons
	lessons_with_progress = []
	for lesson in lessons:
		lesson_data = {
			'lesson': lesson,
			'progress': user_progress.get(lesson.id),
			'is_completed': lesson.id in user_progress and user_progress[lesson.id].is_completed
		}
		lessons_with_progress.append(lesson_data)
	
	# Count lessons by category
	category_counts = {
		'emotional': lessons.filter(category='emotional').count(),
		'motivational': lessons.filter(category='motivational').count(),
		'wellbeing': lessons.filter(category='wellbeing').count(),
		'coping': lessons.filter(category='coping').count(),
	}
	
	context = {
		'lessons_with_progress': lessons_with_progress,
		'total_lessons': lessons.count(),
		'total_completed': len([p for p in user_progress.values() if p.is_completed]) if request.user.is_authenticated else 0,
		'category_counts': category_counts,
	}
	return render(request, 'micro_lessons.html', context)


@login_required(login_url='login')
@require_http_methods(["POST"])
@csrf_exempt
def api_mark_lesson_complete(request):
	"""API endpoint to mark a lesson as complete."""
	try:
		data = json.loads(request.body)
		lesson_id = data.get('lesson_id')
		time_spent = data.get('time_spent_seconds', 0)
		
		if not lesson_id:
			return JsonResponse({'success': False, 'error': 'lesson_id required'}, status=400)
		
		lesson = MicroLesson.objects.get(id=lesson_id)
		progress, created = UserMicroLessonProgress.objects.update_or_create(
			user=request.user,
			lesson=lesson,
			defaults={
				'is_completed': True,
				'completed_at': datetime.now(),
				'time_spent_seconds': time_spent,
			}
		)
		
		return JsonResponse({
			'success': True,
			'message': 'Lesson marked as complete',
			'completed_at': progress.completed_at.isoformat(),
		})
	except MicroLesson.DoesNotExist:
		return JsonResponse({'success': False, 'error': 'Lesson not found'}, status=404)
	except Exception as e:
		return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_http_methods(["GET"])
def api_lesson_details(request, lesson_id):
	"""API endpoint to get full lesson details including content."""
	try:
		lesson = MicroLesson.objects.get(id=lesson_id, is_published=True)
		
		lesson_data = {
			'id': lesson.id,
			'title': lesson.title,
			'category': lesson.category,
			'category_display': lesson.get_category_display(),
			'icon': lesson.icon,
			'duration_minutes': lesson.duration_minutes,
			'description': lesson.description,
			'key_concepts': lesson.key_concepts,
			'practical_exercises': lesson.practical_exercises,
			'content': lesson.content,
			'created_at': lesson.created_at.isoformat(),
			'updated_at': lesson.updated_at.isoformat(),
		}
		
		# Add user progress if authenticated
		if request.user.is_authenticated:
			try:
				progress = UserMicroLessonProgress.objects.get(
					user=request.user,
					lesson=lesson
				)
				lesson_data['user_progress'] = {
					'is_completed': progress.is_completed,
					'completed_at': progress.completed_at.isoformat() if progress.completed_at else None,
					'time_spent_seconds': progress.time_spent_seconds,
					'started_at': progress.started_at.isoformat(),
					'last_accessed': progress.last_accessed.isoformat(),
				}
			except UserMicroLessonProgress.DoesNotExist:
				lesson_data['user_progress'] = None
		
		return JsonResponse({'success': True, 'lesson': lesson_data})
	except MicroLesson.DoesNotExist:
		return JsonResponse({'success': False, 'error': 'Lesson not found'}, status=404)
	except Exception as e:
		return JsonResponse({'success': False, 'error': str(e)}, status=500)


def summary(request):
	"""Render the Summary page with user activity and reflections."""
	user = request.user
	
	# Handle anonymous users
	if not user.is_authenticated:
		context = {
			'user': user,
			'profile': None,
			'total_messages': 0,
			'total_conversations': 0,
			'completed_exercises': 0,
			'mood_checkins': [],
			'recent_messages': [],
			'recent_activities': [],
			'avg_wellness': 0,
		}
		return render(request, 'summary.html', context)
	
	profile_obj, _ = UserProfile.objects.get_or_create(user=user)
	
	# Gather aggregated stats for the summary
	total_messages = user.messages.count()
	total_conversations = user.conversation_sessions.count()
	completed_exercises = user.exercise_progress.filter(completed=True).count()
	mood_checkins = user.mood_checkins.order_by('-created_at')[:7]  # Last 7 mood check-ins
	recent_messages = user.messages.order_by('-created_at')[:5]  # Last 5 messages
	recent_activities = user.activity_records.order_by('-created_at')[:5]  # Last 5 activities
	avg_wellness = profile_obj.wellness_score if profile_obj.wellness_score else 50
	
	context = {
		'user': user,
		'profile': profile_obj,
		'total_messages': total_messages,
		'total_conversations': total_conversations,
		'completed_exercises': completed_exercises,
		'mood_checkins': mood_checkins,
		'recent_messages': recent_messages,
		'recent_activities': recent_activities,
		'avg_wellness': avg_wellness,
	}
	
	return render(request, 'summary.html', context)


def more(request):
	"""Render the More page - hub for Summary, Homework, Assessments, Meditations, and Favorites."""
	return render(request, 'more.html')


def homework(request):
	"""Render a Homework page showing assigned exercises and progress for the user."""
	user = request.user
	
	# Handle anonymous users
	if not user.is_authenticated:
		available = Exercise.objects.all().order_by('-created_at')[:12]
		context = {
			'assigned': [],
			'available': available,
			'total_assigned': 0,
			'total_completed': 0,
		}
		return render(request, 'homework.html', context)
	
	# Exercises assigned to the user (via ExerciseProgress)
	assigned = ExerciseProgress.objects.filter(user=user).select_related('exercise')

	# Available exercises (top picks / newest)
	available = Exercise.objects.all().order_by('-created_at')[:12]

	# Simple aggregates
	total_assigned = assigned.count()
	total_completed = assigned.filter(completed=True).count()

	context = {
		'assigned': assigned,
		'available': available,
		'total_assigned': total_assigned,
		'total_completed': total_completed,
	}
	return render(request, 'homework.html', context)


def quiz(request):
	return render(request, 'quiz.html')


def mood(request):
	return render(request, 'mood.html')


def meditations(request):
	"""Render Meditations page — show meditation and calming content from MoodContent."""
	# Fetch meditation/relaxation content (filter by content_type = 'meditation')
	meditations_all = MoodContent.objects.filter(content_type='meditation').order_by('-is_featured', '-created_at')
	meditations_list = meditations_all[:20]
	
	# Aggregate stats
	total_meditations = meditations_all.count()
	featured = meditations_all.filter(is_featured=True).count()
	
	context = {
		'meditations': meditations_list,
		'total_meditations': total_meditations,
		'featured_count': featured,
	}
	return render(request, 'meditations.html', context)


def favorites(request):
	"""Render Favorites page — show user's favorite exercises and guided imagery sessions."""
	user = request.user
	
	# Handle anonymous users
	if not user.is_authenticated:
		context = {
			'favorite_exercises': [],
			'favorite_imagery': [],
			'favorite_visualizations': [],
			'total_favorites': 0,
			'avg_rating': 0,
		}
		return render(request, 'favorites.html', context)
	
	# Get user's exercises with highest ratings (filter by rating >= 4)
	favorite_exercises = user.exercise_progress.filter(rating__gte=4).select_related('exercise').order_by('-rating')[:10]
	
	# Get user's guided imagery sessions (favorites)
	favorite_imagery = user.guided_imagery_sessions.order_by('-effectiveness_rating')[:8]
	
	# Get user's visualization sessions (positive mental rehearsal favorites)
	favorite_visualizations = user.visualizations.order_by('-created_at')[:6]
	
	# Aggregate stats
	total_favorites = favorite_exercises.count() + favorite_imagery.count()
	avg_rating = 0
	if favorite_exercises:
		avg_rating = int(favorite_exercises.aggregate(models.Avg('rating'))['rating__avg'] or 0)
	
	context = {
		'favorite_exercises': favorite_exercises,
		'favorite_imagery': favorite_imagery,
		'favorite_visualizations': favorite_visualizations,
		'total_favorites': total_favorites,
		'avg_rating': avg_rating,
	}
	return render(request, 'favorites.html', context)


def assessments(request):
	"""Render Assessments page — show recent mood check-ins and brief stats."""
	user = request.user
	
	# Handle anonymous users
	if not user.is_authenticated:
		context = {
			'recent_checkins': [],
			'total_checkins': 0,
			'avg_wellness': 0,
			'profile': None,
		}
		return render(request, 'assessments.html', context)
	
	profile_obj, _ = UserProfile.objects.get_or_create(user=user)

	# Recent mood check-ins (last 10)
	recent_checkins = user.mood_checkins.order_by('-created_at')[:10]

	# Aggregates
	total_checkins = user.mood_checkins.count()
	avg_wellness = 0
	if total_checkins:
		avg_wellness = int(user.mood_checkins.aggregate(Avg('wellness_score'))['wellness_score__avg'] or profile_obj.wellness_score)
	else:
		avg_wellness = profile_obj.wellness_score

	context = {
		'recent_checkins': recent_checkins,
		'total_checkins': total_checkins,
		'avg_wellness': avg_wellness,
		'profile': profile_obj,
	}

	return render(request, 'assessments.html', context)


def dual_chatbot(request):
	"""Render the dual-purpose medical & mental health chatbot."""
	if not request.user.is_authenticated:
		return redirect('login')
	return render(request, 'chatbot.html')


def dashboard(request):
	return render(request, 'dashboard.html')


@login_required
def profile(request):
	"""Render a simple profile page for the logged-in user."""
	profile_obj, _ = UserProfile.objects.get_or_create(user=request.user)
	user = request.user

	# Aggregated stats
	conversation_count = user.conversation_sessions.count()
	message_count = user.messages.count()
	completed_exercises = user.exercise_progress.filter(completed=True).count()
	mood_checkins = list(user.mood_checkins.order_by('-created_at')[:5])
	recent_sessions = list(user.conversation_sessions.order_by('-updated_at')[:5])
	recent_messages = list(user.messages.order_by('-created_at')[:6])

	context = {
		'profile': profile_obj,
		'conversation_count': conversation_count,
		'message_count': message_count,
		'completed_exercises': completed_exercises,
		'recent_sessions': recent_sessions,
		'recent_messages': recent_messages,
		'recent_mood_checkins': mood_checkins,
	}

	return render(request, 'profile.html', context)


def health_check(request):
	return HttpResponse('OK')


# === AUTH ENDPOINTS ===
@csrf_exempt
def api_register(request):
	"""Create a new user. Accepts POST with JSON: full_name, email, password."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	full_name = (data.get('full_name') or data.get('name') or '').strip()
	email = (data.get('email') or '').strip()
	password = data.get('password') or ''

	if not email or not password:
		return JsonResponse({'success': False, 'message': 'Email and password required.'}, status=400)

	if User.objects.filter(username=email).exists() or User.objects.filter(email=email).exists():
		return JsonResponse({'success': False, 'message': 'Email already registered.'}, status=409)

	# Create user
	user = User.objects.create_user(username=email, email=email, password=password, first_name=full_name)
	# Create profile automatically
	UserProfile.objects.create(user=user)
	user.save()

	# Log in immediately
	user = authenticate(request, username=email, password=password)
	if user:
		auth_login(request, user)

	return JsonResponse({'success': True, 'message': 'Account created successfully.', 'user': serialize_user(user)})


@csrf_exempt
@csrf_exempt
def api_login(request):
	"""Authenticate user. Accepts POST with JSON: email, password."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	try:
		if hasattr(data, 'dict'):
			data = data.dict()
	except Exception:
		pass

	email = (data.get('email') or data.get('signinEmail') or '').strip()
	username_field = (data.get('username') or '').strip()
	password = data.get('password') or data.get('signinPassword') or ''

	if not (email or username_field) or not password:
		return JsonResponse({'success': False, 'message': 'Email and password required.'}, status=400)

	identifier = username_field if username_field else email
	user = authenticate(request, username=identifier, password=password)
	
	if user is None and email and '@' in email:
		try:
			u = User.objects.filter(email__iexact=email).first()
			if u:
				user = authenticate(request, username=u.username, password=password)
		except Exception:
			user = None

	if user is not None:
		auth_login(request, user)
		return JsonResponse({'success': True, 'message': 'Logged in successfully.', 'user': serialize_user(user)})

	return JsonResponse({'success': False, 'message': 'Invalid credentials.'}, status=401)


@csrf_exempt
def api_logout(request):
	"""Log out current user."""
	if request.method not in ('POST', 'GET'):
		return JsonResponse({'error': 'POST or GET required'}, status=405)

	auth_logout(request)
	return JsonResponse({'success': True, 'message': 'Logged out.'})


@csrf_exempt
@require_login
def api_profile_get(request):
	"""Get current user profile."""
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)

	profile, _ = UserProfile.objects.get_or_create(user=request.user)
	return JsonResponse({
		'success': True,
		'profile': {
			'bio': profile.bio,
			'mood': profile.mood,
			'wellness_score': profile.wellness_score,
		}
	})


@csrf_exempt
@require_login
def api_profile_update(request):
	"""Update user profile."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	profile, _ = UserProfile.objects.get_or_create(user=request.user)
	
	if 'bio' in data:
		profile.bio = data.get('bio', '')
	if 'mood' in data:
		mood = data.get('mood', '')
		if mood in dict(UserProfile.MOOD_CHOICES):
			profile.mood = mood
	if 'wellness_score' in data:
		try:
			score = int(data.get('wellness_score', 50))
			profile.wellness_score = max(0, min(100, score))
		except ValueError:
			pass
	
	profile.save()
	return JsonResponse({'success': True, 'message': 'Profile updated.', 'profile': {
		'bio': profile.bio,
		'mood': profile.mood,
		'wellness_score': profile.wellness_score,
	}})


# === CHAT ENDPOINTS ===
@csrf_exempt
def api_chat(request):
	"""Chat with the AI assistant (supports both authenticated and anonymous)."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	message = (data.get('message') or '').strip()
	if not message:
		return JsonResponse({'success': False, 'reply': 'Please provide a message.'}, status=400)

	# Get user profile for context
	profile = None
	user_mood = 'neutral'
	recent_messages = []
	
	if request.user.is_authenticated:
		profile, _ = UserProfile.objects.get_or_create(user=request.user)
		user_mood = profile.mood

	# Get recent messages for context (if authenticated)
	if request.user.is_authenticated:
		recent_messages = list(ChatMessage.objects.filter(
			user=request.user
		).order_by('-created_at')[:10].values(
			'message', 'reply', 'user_sentiment', 'context_keywords', 'response_type'
		))
		# Convert to list of dicts for processing
		recent_messages = [{
			'role': 'user' if i % 2 == 0 else 'assistant',
			'content': m.get('message', m.get('reply', '')),
			'sentiment': m.get('user_sentiment', 'neutral'),
			'keywords': json.loads(m.get('context_keywords', '[]')) if isinstance(m.get('context_keywords'), str) else m.get('context_keywords', [])
		} for i, m in enumerate(recent_messages)]
	
	# Process message with advanced AI engine
	ai_result = process_user_message(message, recent_messages, user_mood)
	reply = ai_result['response']
	sentiment = ai_result['sentiment']
	keywords = ai_result['keywords']
	response_type = ai_result['response_type']
	
	# Save to database if user is authenticated
	if request.user.is_authenticated and profile:
		# Get or create active session
		session = ConversationSession.objects.filter(
			user=request.user,
			is_active=True
		).last()
		
		if not session:
			session = ConversationSession.objects.create(
				user=request.user,
				title=f"Conversation - {datetime.now().strftime('%Y-%m-%d %H:%M')}",
				mood_before=profile.mood
			)
		
		# Create chat message with AI metadata
		chat_msg = ChatMessage.objects.create(
			user=request.user,
			session=session,
			message=message,
			reply=reply,
			mood_before=profile.mood,
			mood_after=profile.mood,
			user_sentiment=sentiment,
			context_keywords=json.dumps(keywords),
			response_type=response_type,
		)
		
		# Update session metadata
		session.total_messages = session.messages.count()
		if not session.primary_topic and keywords:
			session.primary_topic = keywords[0]
		session.save()
		
		# Update mood if provided
		if 'mood' in data:
			profile.mood = data.get('mood', 'neutral')
			profile.save()

	return JsonResponse({
		'success': True,
		'reply': reply,
		'sentiment': sentiment,
		'keywords': keywords,
		'response_type': response_type,
		'exercise_recommendation': ai_result.get('exercise_recommendation', {})
	})


@csrf_exempt
@require_login
def api_chat_history(request):
	"""Get chat history for authenticated user."""
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)

	messages = ChatMessage.objects.filter(user=request.user)[:50]  # Last 50
	return JsonResponse({
		'success': True,
		'messages': [serialize_message(m) for m in messages]
	})


@csrf_exempt
@require_login
def api_chat_clear(request):
	"""Clear chat history."""
	if request.method not in ('POST', 'DELETE'):
		return JsonResponse({'error': 'POST or DELETE required'}, status=405)

	ChatMessage.objects.filter(user=request.user).delete()
	return JsonResponse({'success': True, 'message': 'Chat history cleared.'})


# === EXERCISE ENDPOINTS ===
@csrf_exempt
def api_exercises_list(request):
	"""List all exercises."""
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)

	exercises = Exercise.objects.all()
	return JsonResponse({
		'success': True,
		'exercises': [serialize_exercise(e) for e in exercises]
	})


@csrf_exempt
@require_login
def api_exercises_progress(request):
	"""Get user's exercise progress."""
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)

	progress = ExerciseProgress.objects.filter(user=request.user)
	return JsonResponse({
		'success': True,
		'progress': [{
			'exercise_id': p.exercise.id,
			'title': p.exercise.title,
			'completed': p.completed,
			'rating': p.rating,
			'completed_at': p.completed_at.isoformat() if p.completed_at else None,
		} for p in progress]
	})


@csrf_exempt
@require_login
def api_triggers_list(request):
	"""List triggers for the authenticated user."""
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)

	triggers = TriggerEntry.objects.filter(user=request.user)[:100]
	results = []
	for t in triggers:
		results.append({
			'id': t.id,
			'title': t.title,
			'description': t.description,
			'trigger_type': t.trigger_type,
			'context': t.context,
			'intensity': t.intensity,
			'automatic_thoughts': t.automatic_thoughts_list,
			'emotions': t.emotions,
			'coping_suggestion': t.coping_suggestion,
			'related_exercise_id': t.related_exercise.id if t.related_exercise else None,
			'created_at': t.created_at.isoformat(),
		})

	return JsonResponse({'success': True, 'triggers': results})


@csrf_exempt
@require_login
def api_triggers_create(request):
	"""Create a TriggerEntry from JSON POST body."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	title = data.get('title', '')
	description = data.get('description', '')
	trigger_type = data.get('trigger_type', 'external')
	context = data.get('context', {})
	try:
		intensity = int(data.get('intensity', 5))
	except Exception:
		intensity = 5
	automatic_thoughts = data.get('automatic_thoughts', [])
	emotions = data.get('emotions', [])
	coping = data.get('coping_suggestion', '')
	related_ex_id = data.get('related_exercise_id')

	related_ex = None
	if related_ex_id:
		try:
			related_ex = Exercise.objects.get(id=int(related_ex_id))
		except Exception:
			related_ex = None

	t = TriggerEntry.objects.create(
		user=request.user,
		title=title,
		description=description,
		trigger_type=trigger_type,
		context=context if isinstance(context, dict) else {},
		intensity=max(0, min(10, intensity)),
		automatic_thoughts_list=automatic_thoughts if isinstance(automatic_thoughts, list) else [],
		emotions=emotions if isinstance(emotions, list) else [],
		coping_suggestion=coping,
		related_exercise=related_ex,
	)

	return JsonResponse({'success': True, 'trigger_id': t.id})


@csrf_exempt
@require_login
def api_mood_checkins_list(request):
	"""List MoodCheckIn entries for the authenticated user."""
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)

	checkins = MoodCheckIn.objects.filter(user=request.user)[:200]
	results = []
	for c in checkins:
		results.append({
			'id': c.id,
			'mood': c.mood,
			'wellness_score': c.wellness_score,
			'note': c.note,
			'triggers': c.triggers,
			'created_at': c.created_at.isoformat(),
		})

	return JsonResponse({'success': True, 'checkins': results})


@csrf_exempt
@require_login
def api_mood_checkins_create(request):
	"""Create a MoodCheckIn for the authenticated user from JSON POST body."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	mood = (data.get('mood') or 'neutral').strip()
	try:
		wellness = int(data.get('wellness_score', 50))
	except Exception:
		wellness = 50
	note = data.get('note', '') or ''
	triggers = data.get('triggers', [])

	# Accept comma-separated string or JSON list
	if isinstance(triggers, str):
		try:
			triggers = json.loads(triggers)
		except Exception:
			triggers = [t.strip() for t in triggers.split(',') if t.strip()]

	checkin = MoodCheckIn.objects.create(
		user=request.user,
		mood=mood if mood in dict(UserProfile.MOOD_CHOICES) else 'neutral',
		wellness_score=max(0, min(100, wellness)),
		note=note,
		triggers=triggers if isinstance(triggers, list) else [],
	)

	return JsonResponse({'success': True, 'id': checkin.id, 'created_at': checkin.created_at.isoformat()})


@csrf_exempt
@require_login
def api_mood_checkins_delete(request, checkin_id):
	"""Delete a MoodCheckIn by id for the authenticated user."""
	if request.method not in ('POST', 'DELETE'):
		return JsonResponse({'error': 'POST or DELETE required'}, status=405)

	try:
		c = MoodCheckIn.objects.get(id=checkin_id, user=request.user)
	except MoodCheckIn.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)

	c.delete()
	return JsonResponse({'success': True})


@csrf_exempt
@require_login
def api_mood_checkins_update(request, checkin_id):
	"""Update a MoodCheckIn entry for the authenticated user."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		c = MoodCheckIn.objects.get(id=checkin_id, user=request.user)
	except MoodCheckIn.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	mood = (data.get('mood') or c.mood).strip()
	try:
		wellness = int(data.get('wellness_score', c.wellness_score))
	except Exception:
		wellness = c.wellness_score
	note = data.get('note', c.note) or ''
	triggers = data.get('triggers', c.triggers)
	if isinstance(triggers, str):
		try:
			triggers = json.loads(triggers)
		except Exception:
			triggers = [t.strip() for t in triggers.split(',') if t.strip()]

	c.mood = mood if mood in dict(UserProfile.MOOD_CHOICES) else c.mood
	c.wellness_score = max(0, min(100, wellness))
	c.note = note
	c.triggers = triggers if isinstance(triggers, list) else c.triggers
	c.save()

	return JsonResponse({'success': True, 'id': c.id, 'updated_at': c.updated_at.isoformat() if hasattr(c, 'updated_at') else c.created_at.isoformat()})


@csrf_exempt
@require_login
def api_activity_records_list(request):
	"""List ActivityRecord entries for the authenticated user."""
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)

	recs = ActivityRecord.objects.filter(user=request.user)[:200]
	out = []
	for r in recs:
		out.append({'id': r.id, 'activity_type': r.activity_type, 'title': r.title, 'duration_minutes': r.duration_minutes, 'notes': r.notes, 'mood_before': r.mood_before, 'mood_after': r.mood_after, 'created_at': r.created_at.isoformat()})
	return JsonResponse({'success': True, 'records': out})


@csrf_exempt
@require_login
def api_activity_records_create(request):
	"""Create an ActivityRecord for the authenticated user."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	atype = data.get('activity_type', 'other')
	title = data.get('title', '')
	try:
		duration = int(data.get('duration_minutes', 0))
	except Exception:
		duration = 0
	notes = data.get('notes', '') or ''
	mood_before = data.get('mood_before', 'neutral')
	mood_after = data.get('mood_after', 'neutral')

	rec = ActivityRecord.objects.create(
		user=request.user,
		activity_type=atype,
		title=title,
		duration_minutes=duration,
		notes=notes,
		mood_before=mood_before if mood_before in dict(UserProfile.MOOD_CHOICES) else 'neutral',
		mood_after=mood_after if mood_after in dict(UserProfile.MOOD_CHOICES) else 'neutral',
	)

	return JsonResponse({'success': True, 'id': rec.id, 'created_at': rec.created_at.isoformat()})


@csrf_exempt
@require_login
def api_activity_records_delete(request, rec_id):
	if request.method not in ('POST', 'DELETE'):
		return JsonResponse({'error': 'POST or DELETE required'}, status=405)
	try:
		r = ActivityRecord.objects.get(id=rec_id, user=request.user)
	except ActivityRecord.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)
	r.delete()
	return JsonResponse({'success': True})


# === AUTOMATIC THOUGHTS API ===
@csrf_exempt
@require_login
def api_automatic_thoughts_list(request):
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)

	thoughts = AutomaticThought.objects.filter(user=request.user)[:100]
	return JsonResponse({'success': True, 'thoughts': [serialize_automatic_thought(a) for a in thoughts]})


@csrf_exempt
@require_login
def api_automatic_thoughts_create(request):
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	text = (data.get('text') or '').strip()
	try:
		intensity = int(data.get('intensity', 5))
	except Exception:
		intensity = 5
	tags = data.get('tags', [])
	related_trigger_id = data.get('related_trigger_id')

	if not text:
		return JsonResponse({'success': False, 'message': 'Text is required.'}, status=400)

	related_trigger = None
	if related_trigger_id:
		try:
			related_trigger = TriggerEntry.objects.get(id=int(related_trigger_id), user=request.user)
		except Exception:
			related_trigger = None

	a = AutomaticThought.objects.create(
		user=request.user,
		text=text,
		intensity=max(0, min(10, intensity)),
		tags=tags if isinstance(tags, list) else [],
		related_trigger=related_trigger,
	)

	return JsonResponse({'success': True, 'id': a.id, 'created_at': a.created_at.isoformat()})


@csrf_exempt
@require_login
def api_challenge_thoughts_create(request):
	"""Create a ChallengeThought from JSON POST body."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	original_id = data.get('original_thought_id')
	original_text = (data.get('original_text') or '').strip()
	distortions = data.get('distortions', [])
	evidence_for = data.get('evidence_for', '')
	evidence_against = data.get('evidence_against', '')
	alternative = data.get('alternative', '')
	try:
		new_intensity = int(data.get('new_intensity', 5))
	except Exception:
		new_intensity = 5
	notes = data.get('notes', '')

	original_obj = None
	if original_id:
		try:
			original_obj = AutomaticThought.objects.get(id=int(original_id), user=request.user)
		except Exception:
			original_obj = None

	# Ensure we at least have some text
	if not original_text and not original_obj:
		return JsonResponse({'success': False, 'message': 'Original thought text required.'}, status=400)

	from .models import ChallengeThought
	c = ChallengeThought.objects.create(
		user=request.user,
		original_thought=original_obj,
		original_text=original_text or (original_obj.text if original_obj else ''),
		distortions=distortions if isinstance(distortions, list) else [],
		evidence_for=evidence_for,
		evidence_against=evidence_against,
		alternative=alternative,
		new_intensity=max(0, min(10, new_intensity)),
		notes=notes,
	)

	return JsonResponse({'success': True, 'id': c.id, 'created_at': c.created_at.isoformat()})


@csrf_exempt
@require_login
def api_challenge_thoughts_list(request):
	"""List ChallengeThoughts for the authenticated user."""
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)

	from .models import ChallengeThought
	challenges = ChallengeThought.objects.filter(user=request.user)[:200]
	results = []
	for ch in challenges:
		results.append({
			'id': ch.id,
			'original_thought_id': ch.original_thought.id if ch.original_thought else None,
			'original_text': ch.original_text,
			'distortions': ch.distortions,
			'evidence_for': ch.evidence_for,
			'evidence_against': ch.evidence_against,
			'alternative': ch.alternative,
			'new_intensity': ch.new_intensity,
			'notes': ch.notes,
			'created_at': ch.created_at.isoformat(),
		})

	return JsonResponse({'success': True, 'challenges': results})


# Worried entries API removed in revert on 2025-12-08


@csrf_exempt
@require_login
def api_exercise_complete(request, exercise_id):
	"""Mark an exercise as complete."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		exercise = Exercise.objects.get(id=exercise_id)
	except Exercise.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Exercise not found.'}, status=404)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	progress, created = ExerciseProgress.objects.get_or_create(user=request.user, exercise=exercise)
	progress.completed = True
	progress.completed_at = datetime.now()
	progress.rating = min(5, max(1, int(data.get('rating', 5))))
	progress.notes = data.get('notes', '')
	progress.save()

	return JsonResponse({
		'success': True,
		'message': 'Exercise marked as complete.',
		'progress': {
			'completed': progress.completed,
			'rating': progress.rating,
			'completed_at': progress.completed_at.isoformat(),
		}
	})


# === GOAL SETTING ENDPOINTS ===

def goal_setting(request):
	"""Render the Goal Setting page."""
	return render(request, 'goal_setting.html')


@csrf_exempt
@require_login
def api_goals_list(request):
	"""List goals for the authenticated user."""
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)

	goals = Goal.objects.filter(user=request.user)[:200]
	out = []
	for g in goals:
		out.append({
			'id': g.id,
			'title': g.title,
			'description': g.description,
			'smart_breakdown': g.smart_breakdown,
			'priority': g.priority,
			'status': g.status,
			'progress': g.progress,
			'target_date': g.target_date.isoformat() if g.target_date else None,
			'category': g.category,
			'notes': g.notes,
			'created_at': g.created_at.isoformat(),
		})
	return JsonResponse({'success': True, 'goals': out})


@csrf_exempt
@require_login
def api_goals_create(request):
	"""Create a new goal for the authenticated user."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	title = data.get('title', '').strip()
	description = data.get('description', '').strip()
	smart_breakdown = data.get('smart_breakdown', {})
	priority = data.get('priority', 'medium')
	category = data.get('category', '').strip()
	target_date = data.get('target_date', None)
	notes = data.get('notes', '').strip()

	if not title:
		return JsonResponse({'success': False, 'message': 'Title required.'}, status=400)

	if target_date:
		try:
			from datetime import datetime
			target_date = datetime.fromisoformat(target_date).date()
		except Exception:
			target_date = None

	goal = Goal.objects.create(
		user=request.user,
		title=title,
		description=description,
		smart_breakdown=smart_breakdown if isinstance(smart_breakdown, dict) else {},
		priority=priority if priority in ['low', 'medium', 'high'] else 'medium',
		category=category,
		target_date=target_date,
		notes=notes,
	)

	return JsonResponse({'success': True, 'id': goal.id, 'created_at': goal.created_at.isoformat()})


@csrf_exempt
@require_login
def api_goals_update(request, goal_id):
	"""Update a goal for the authenticated user."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		goal = Goal.objects.get(id=goal_id, user=request.user)
	except Goal.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	if 'title' in data:
		goal.title = data.get('title', '').strip()
	if 'description' in data:
		goal.description = data.get('description', '').strip()
	if 'priority' in data:
		priority = data.get('priority', 'medium')
		goal.priority = priority if priority in ['low', 'medium', 'high'] else goal.priority
	if 'status' in data:
		status = data.get('status', 'not_started')
		goal.status = status if status in ['not_started', 'in_progress', 'completed', 'on_hold'] else goal.status
	if 'progress' in data:
		try:
			progress = int(data.get('progress', 0))
			goal.progress = max(0, min(100, progress))
		except Exception:
			pass
	if 'target_date' in data:
		target_date = data.get('target_date')
		if target_date:
			try:
				from datetime import datetime
				goal.target_date = datetime.fromisoformat(target_date).date()
			except Exception:
				pass
	if 'category' in data:
		goal.category = data.get('category', '').strip()
	if 'notes' in data:
		goal.notes = data.get('notes', '').strip()
	if 'smart_breakdown' in data:
		smart_breakdown = data.get('smart_breakdown', {})
		goal.smart_breakdown = smart_breakdown if isinstance(smart_breakdown, dict) else goal.smart_breakdown

	goal.save()
	return JsonResponse({'success': True, 'updated_at': goal.updated_at.isoformat()})


@csrf_exempt
@require_login
def api_goals_delete(request, goal_id):
	"""Delete a goal for the authenticated user."""
	if request.method not in ('POST', 'DELETE'):
		return JsonResponse({'error': 'POST or DELETE required'}, status=405)

	try:
		goal = Goal.objects.get(id=goal_id, user=request.user)
	except Goal.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)

	goal.delete()
	return JsonResponse({'success': True})


# === GUIDED IMAGERY ENDPOINTS ===

def guided_imagery(request):
	"""Render the Guided Imagery page."""
	return render(request, 'guided_imagery.html')


@csrf_exempt
@require_login
def api_guided_imagery_list(request):
	"""List guided imagery sessions for the authenticated user."""
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)

	sessions = GuidedImagery.objects.filter(user=request.user)[:200]
	out = []
	for s in sessions:
		out.append({
			'id': s.id,
			'title': s.title,
			'description': s.description,
			'scenario': s.scenario,
			'duration_minutes': s.duration_minutes,
			'difficulty': s.difficulty,
			'focus_area': s.focus_area,
			'effectiveness_rating': s.effectiveness_rating,
			'notes': s.notes,
			'created_at': s.created_at.isoformat(),
		})
	return JsonResponse({'success': True, 'sessions': out})


@csrf_exempt
@require_login
def api_guided_imagery_create(request):
	"""Create a new guided imagery session."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	title = data.get('title', '').strip()
	description = data.get('description', '').strip()
	scenario = data.get('scenario', '').strip()
	duration_minutes = int(data.get('duration_minutes', 10))
	difficulty = data.get('difficulty', 'beginner')
	focus_area = data.get('focus_area', '').strip()
	effectiveness_rating = int(data.get('effectiveness_rating', 0))

	if not title or not scenario:
		return JsonResponse({'success': False, 'message': 'Title and scenario required.'}, status=400)

	session = GuidedImagery.objects.create(
		user=request.user,
		title=title,
		description=description,
		scenario=scenario,
		duration_minutes=duration_minutes,
		difficulty=difficulty if difficulty in ['beginner', 'intermediate', 'advanced'] else 'beginner',
		focus_area=focus_area,
		effectiveness_rating=max(0, min(10, effectiveness_rating)),
	)

	return JsonResponse({'success': True, 'id': session.id})


@csrf_exempt
@require_login
def api_guided_imagery_update(request, session_id):
	"""Update a guided imagery session."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		session = GuidedImagery.objects.get(id=session_id, user=request.user)
	except GuidedImagery.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	if 'effectiveness_rating' in data:
		session.effectiveness_rating = max(0, min(10, int(data.get('effectiveness_rating', 0))))
	if 'notes' in data:
		session.notes = data.get('notes', '').strip()

	session.save()
	return JsonResponse({'success': True})


@csrf_exempt
@require_login
def api_guided_imagery_delete(request, session_id):
	"""Delete a guided imagery session."""
	if request.method not in ('POST', 'DELETE'):
		return JsonResponse({'error': 'POST or DELETE required'}, status=405)

	try:
		session = GuidedImagery.objects.get(id=session_id, user=request.user)
	except GuidedImagery.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)

	session.delete()
	return JsonResponse({'success': True})


# === FACE YOUR FEARS ENDPOINTS ===

def face_your_fears(request):
	"""Render the Face Your Fears page."""
	return render(request, 'face_your_fears.html')


@csrf_exempt
@require_login
def api_face_fears_list(request):
	"""List fear exposure exercises."""
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)

	exercises = FaceYourFears.objects.filter(user=request.user)[:200]
	out = []
	for e in exercises:
		out.append({
			'id': e.id,
			'fear_description': e.fear_description,
			'exposure_level': e.exposure_level,
			'planned_exposure': e.planned_exposure,
			'anxiety_before': e.anxiety_before,
			'anxiety_after': e.anxiety_after,
			'success': e.success,
			'insights_gained': e.insights_gained,
			'next_exposure_plan': e.next_exposure_plan,
			'created_at': e.created_at.isoformat(),
		})
	return JsonResponse({'success': True, 'exercises': out})


@csrf_exempt
@require_login
def api_face_fears_create(request):
	"""Create a new fear exposure exercise."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	fear_description = data.get('fear_description', '').strip()
	exposure_level = data.get('exposure_level', 'level1')
	planned_exposure = data.get('planned_exposure', '').strip()

	if not fear_description or not planned_exposure:
		return JsonResponse({'success': False, 'message': 'Fear description and planned exposure required.'}, status=400)

	exercise = FaceYourFears.objects.create(
		user=request.user,
		fear_description=fear_description,
		exposure_level=exposure_level if exposure_level in ['level1', 'level2', 'level3'] else 'level1',
		planned_exposure=planned_exposure,
		anxiety_before=int(data.get('anxiety_before', 5)),
	)

	return JsonResponse({'success': True, 'id': exercise.id})


@csrf_exempt
@require_login
def api_face_fears_update(request, exercise_id):
	"""Update a fear exposure exercise."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		exercise = FaceYourFears.objects.get(id=exercise_id, user=request.user)
	except FaceYourFears.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	if 'anxiety_after' in data:
		exercise.anxiety_after = max(0, min(10, int(data.get('anxiety_after', 0))))
	if 'success' in data:
		exercise.success = data.get('success', False) in (True, 'true', '1', 1)
	if 'insights_gained' in data:
		exercise.insights_gained = data.get('insights_gained', '').strip()
	if 'next_exposure_plan' in data:
		exercise.next_exposure_plan = data.get('next_exposure_plan', '').strip()

	exercise.save()
	return JsonResponse({'success': True})


@csrf_exempt
@require_login
def api_face_fears_delete(request, exercise_id):
	"""Delete a fear exposure exercise."""
	if request.method not in ('POST', 'DELETE'):
		return JsonResponse({'error': 'POST or DELETE required'}, status=405)

	try:
		exercise = FaceYourFears.objects.get(id=exercise_id, user=request.user)
	except FaceYourFears.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)

	exercise.delete()
	return JsonResponse({'success': True})


# === WORRY EXPLORATION ENDPOINTS ===

def worry_exploration(request):
	"""Render the Worry Exploration page."""
	return render(request, 'worry_exploration.html')


@csrf_exempt
@require_login
def api_worry_exploration_list(request):
	"""List worry explorations."""
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)

	worries = WorryExploration.objects.filter(user=request.user)[:200]
	out = []
	for w in worries:
		out.append({
			'id': w.id,
			'worry_statement': w.worry_statement,
			'worry_intensity': w.worry_intensity,
			'worry_category': w.worry_category,
			'root_cause': w.root_cause,
			'realistic_assessment': w.realistic_assessment,
			'reframed_worry': w.reframed_worry,
			'new_intensity': w.new_intensity,
			'coping_strategies': w.coping_strategies,
			'created_at': w.created_at.isoformat(),
		})
	return JsonResponse({'success': True, 'worries': out})


@csrf_exempt
@require_login
def api_worry_exploration_create(request):
	"""Create a new worry exploration."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	worry_statement = data.get('worry_statement', '').strip()
	worry_category = data.get('worry_category', '').strip()
	realistic_assessment = data.get('realistic_assessment', '').strip()
	reframed_worry = data.get('reframed_worry', '').strip()

	if not worry_statement:
		return JsonResponse({'success': False, 'message': 'Worry statement required.'}, status=400)

	worry = WorryExploration.objects.create(
		user=request.user,
		worry_statement=worry_statement,
		worry_intensity=max(0, min(10, int(data.get('worry_intensity', 5)))),
		worry_category=worry_category,
		root_cause=data.get('root_cause', '').strip(),
		realistic_assessment=realistic_assessment,
		catastrophic_thinking=data.get('catastrophic_thinking', '').strip(),
		reframed_worry=reframed_worry,
		new_intensity=max(0, min(10, int(data.get('new_intensity', 3)))),
		coping_strategies=data.get('coping_strategies', []) if isinstance(data.get('coping_strategies'), list) else [],
	)

	return JsonResponse({'success': True, 'id': worry.id})


@csrf_exempt
@require_login
def api_worry_exploration_delete(request, worry_id):
	"""Delete a worry exploration."""
	if request.method not in ('POST', 'DELETE'):
		return JsonResponse({'error': 'POST or DELETE required'}, status=405)

	try:
		worry = WorryExploration.objects.get(id=worry_id, user=request.user)
	except WorryExploration.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)

	worry.delete()
	return JsonResponse({'success': True})


# === CHALLENGING RULES ENDPOINTS ===

def challenging_rules(request):
	"""Render the Challenging Rules page."""
	return render(request, 'challenging_rules.html')


@csrf_exempt
@require_login
def api_challenge_rules_list(request):
	"""List challenge rules entries."""
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)

	rules = ChallengeRules.objects.filter(user=request.user)[:200]
	out = []
	for r in rules:
		out.append({
			'id': r.id,
			'rigid_rule': r.rigid_rule,
			'impact_on_life': r.impact_on_life,
			'rule_strength': r.rule_strength,
			'evidence_supporting': r.evidence_supporting,
			'evidence_against': r.evidence_against,
			'exceptions_to_rule': r.exceptions_to_rule,
			'more_flexible_belief': r.more_flexible_belief,
			'flexibility_confidence': r.flexibility_confidence,
			'created_at': r.created_at.isoformat(),
		})
	return JsonResponse({'success': True, 'rules': out})


@csrf_exempt
@require_login
def api_challenge_rules_create(request):
	"""Create a new challenge rules entry."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	rigid_rule = data.get('rigid_rule', '').strip()
	more_flexible_belief = data.get('more_flexible_belief', '').strip()

	if not rigid_rule:
		return JsonResponse({'success': False, 'message': 'Rigid rule required.'}, status=400)

	rule = ChallengeRules.objects.create(
		user=request.user,
		rigid_rule=rigid_rule,
		impact_on_life=data.get('impact_on_life', '').strip(),
		rule_strength=max(0, min(10, int(data.get('rule_strength', 7)))),
		evidence_supporting=data.get('evidence_supporting', '').strip(),
		evidence_against=data.get('evidence_against', '').strip(),
		exceptions_to_rule=data.get('exceptions_to_rule', '').strip(),
		more_flexible_belief=more_flexible_belief,
		flexibility_confidence=max(0, min(10, int(data.get('flexibility_confidence', 5)))),
	)

	return JsonResponse({'success': True, 'id': rule.id})


@csrf_exempt
@require_login
def api_challenge_rules_delete(request, rule_id):
	"""Delete a challenge rules entry."""
	if request.method not in ('POST', 'DELETE'):
		return JsonResponse({'error': 'POST or DELETE required'}, status=405)

	try:
		rule = ChallengeRules.objects.get(id=rule_id, user=request.user)
	except ChallengeRules.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)

	rule.delete()
	return JsonResponse({'success': True})


# === VISUALIZATION ENDPOINTS ===

def visualization_page(request):
	"""Render the Visualization page."""
	return render(request, 'visualization.html')


@csrf_exempt
@require_login
def api_visualization_list(request):
	"""List visualizations."""
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)

	vizs = Visualization.objects.filter(user=request.user)[:200]
	out = []
	for v in vizs:
		out.append({
			'id': v.id,
			'goal_or_situation': v.goal_or_situation,
			'visualization_description': v.visualization_description,
			'duration_minutes': v.duration_minutes,
			'senses_engaged': v.senses_engaged,
			'confidence_before': v.confidence_before,
			'confidence_after': v.confidence_after,
			'detailed_outcome': v.detailed_outcome,
			'obstacles_anticipated': v.obstacles_anticipated,
			'coping_strategies': v.coping_strategies,
			'created_at': v.created_at.isoformat(),
		})
	return JsonResponse({'success': True, 'visualizations': out})


@csrf_exempt
@require_login
def api_visualization_create(request):
	"""Create a new visualization."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	goal_or_situation = data.get('goal_or_situation', '').strip()
	visualization_description = data.get('visualization_description', '').strip()

	if not goal_or_situation or not visualization_description:
		return JsonResponse({'success': False, 'message': 'Goal/situation and visualization description required.'}, status=400)

	viz = Visualization.objects.create(
		user=request.user,
		goal_or_situation=goal_or_situation,
		visualization_description=visualization_description,
		duration_minutes=int(data.get('duration_minutes', 5)),
		senses_engaged=data.get('senses_engaged', []) if isinstance(data.get('senses_engaged'), list) else [],
		confidence_before=max(0, min(10, int(data.get('confidence_before', 5)))),
		detailed_outcome=data.get('detailed_outcome', '').strip(),
		obstacles_anticipated=data.get('obstacles_anticipated', '').strip(),
		coping_strategies=data.get('coping_strategies', []) if isinstance(data.get('coping_strategies'), list) else [],
	)

	return JsonResponse({'success': True, 'id': viz.id})


@csrf_exempt
@require_login
def api_visualization_update(request, viz_id):
	"""Update a visualization."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		viz = Visualization.objects.get(id=viz_id, user=request.user)
	except Visualization.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	if 'confidence_after' in data:
		viz.confidence_after = max(0, min(10, int(data.get('confidence_after', 0))))

	viz.save()
	return JsonResponse({'success': True})


@csrf_exempt
@require_login
def api_visualization_delete(request, viz_id):
	"""Delete a visualization."""
	if request.method not in ('POST', 'DELETE'):
		return JsonResponse({'error': 'POST or DELETE required'}, status=405)

	try:
		viz = Visualization.objects.get(id=viz_id, user=request.user)
	except Visualization.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)

	viz.delete()
	return JsonResponse({'success': True})


# === WHAT-IF EXERCISE ENDPOINTS ===

def whatif_exercise(request):
	"""Render the What-If Exercise page."""
	return render(request, 'whatif_exercise.html')


@csrf_exempt
@require_login
def api_whatif_list(request):
	"""List what-if exercises."""
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)

	exercises = WhatIfExercise.objects.filter(user=request.user)[:200]
	out = []
	for e in exercises:
		out.append({
			'id': e.id,
			'scenario': e.scenario,
			'likelihood_rating': e.likelihood_rating,
			'potential_problems': e.potential_problems,
			'solutions_brainstormed': e.solutions_brainstormed,
			'best_solution': e.best_solution,
			'action_steps': e.action_steps,
			'confidence_in_plan': e.confidence_in_plan,
			'resources_needed': e.resources_needed,
			'created_at': e.created_at.isoformat(),
		})
	return JsonResponse({'success': True, 'exercises': out})


@csrf_exempt
@require_login
def api_whatif_create(request):
	"""Create a new what-if exercise."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	try:
		data = json.loads(request.body.decode('utf-8')) if request.body else request.POST
	except Exception:
		data = request.POST

	scenario = data.get('scenario', '').strip()
	best_solution = data.get('best_solution', '').strip()

	if not scenario:
		return JsonResponse({'success': False, 'message': 'Scenario required.'}, status=400)

	exercise = WhatIfExercise.objects.create(
		user=request.user,
		scenario=scenario,
		likelihood_rating=max(0, min(10, int(data.get('likelihood_rating', 3)))),
		potential_problems=data.get('potential_problems', []) if isinstance(data.get('potential_problems'), list) else [],
		solutions_brainstormed=data.get('solutions_brainstormed', []) if isinstance(data.get('solutions_brainstormed'), list) else [],
		best_solution=best_solution,
		action_steps=data.get('action_steps', []) if isinstance(data.get('action_steps'), list) else [],
		confidence_in_plan=max(0, min(10, int(data.get('confidence_in_plan', 5)))),
		resources_needed=data.get('resources_needed', '').strip(),
	)

	return JsonResponse({'success': True, 'id': exercise.id})


@csrf_exempt
@require_login
def api_whatif_delete(request, exercise_id):
	"""Delete a what-if exercise."""
	if request.method not in ('POST', 'DELETE'):
		return JsonResponse({'error': 'POST or DELETE required'}, status=405)

	try:
		exercise = WhatIfExercise.objects.get(id=exercise_id, user=request.user)
	except WhatIfExercise.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)

	exercise.delete()
	return JsonResponse({'success': True})


# ==================== SELF-MANAGEMENT VIEWS ====================

@login_required
def self_management_page(request):
	"""Render self-management page."""
	return render(request, 'self_management.html')


@csrf_exempt
@require_login
def api_self_management_list(request):
	"""Get user's self-management entries."""
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)
	
	entries = SelfManagement.objects.filter(user=request.user)
	data = [{
		'id': e.id,
		'challenge_faced': e.challenge_faced,
		'coping_strategies': e.coping_strategies,
		'effectiveness': e.effectiveness,
		'used': e.used,
		'outcome': e.outcome,
		'confidence': e.confidence,
		'notes': e.notes,
		'created_at': e.created_at.isoformat(),
	} for e in entries]
	return JsonResponse({'success': True, 'data': data})


@csrf_exempt
@require_login
def api_self_management_create(request):
	"""Create a self-management entry."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)
	
	data = json.loads(request.body)
	coping_strategies = data.get('coping_strategies', [])
	if isinstance(coping_strategies, str):
		coping_strategies = [s.strip() for s in coping_strategies.split(',') if s.strip()]
	
	entry = SelfManagement.objects.create(
		user=request.user,
		challenge_faced=data.get('challenge_faced', ''),
		coping_strategies=coping_strategies,
		effectiveness=int(data.get('effectiveness', 5)),
		used=data.get('used', False) == True,
		outcome=data.get('outcome', ''),
		confidence=int(data.get('confidence', 5)),
		notes=data.get('notes', '')
	)
	return JsonResponse({'success': True, 'data': {'id': entry.id}})


@csrf_exempt
@require_login
def api_self_management_update(request, entry_id):
	"""Update a self-management entry."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)
	
	try:
		entry = SelfManagement.objects.get(id=entry_id, user=request.user)
	except SelfManagement.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)
	
	data = json.loads(request.body)
	entry.challenge_faced = data.get('challenge_faced', entry.challenge_faced)
	coping_strategies = data.get('coping_strategies', entry.coping_strategies)
	if isinstance(coping_strategies, str):
		coping_strategies = [s.strip() for s in coping_strategies.split(',') if s.strip()]
	entry.coping_strategies = coping_strategies
	entry.effectiveness = int(data.get('effectiveness', entry.effectiveness))
	entry.used = data.get('used', entry.used) == True
	entry.outcome = data.get('outcome', entry.outcome)
	entry.confidence = int(data.get('confidence', entry.confidence))
	entry.notes = data.get('notes', entry.notes)
	entry.save()
	return JsonResponse({'success': True})


@csrf_exempt
@require_login
def api_self_management_delete(request, entry_id):
	"""Delete a self-management entry."""
	if request.method not in ('POST', 'DELETE'):
		return JsonResponse({'error': 'POST or DELETE required'}, status=405)
	
	try:
		entry = SelfManagement.objects.get(id=entry_id, user=request.user)
	except SelfManagement.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)
	
	entry.delete()
	return JsonResponse({'success': True})


# ==================== SELF-COMPASSION VIEWS ====================

@login_required
def self_compassion_page(request):
	"""Render self-compassion page."""
	return render(request, 'self_compassion.html')


@csrf_exempt
@require_login
def api_self_compassion_list(request):
	"""Get user's self-compassion entries."""
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)
	
	entries = SelfCompassion.objects.filter(user=request.user)
	data = [{
		'id': e.id,
		'situation': e.situation,
		'self_criticism_before': e.self_criticism_before,
		'self_compassion_message': e.self_compassion_message,
		'compassion_intensity': e.compassion_intensity,
		'body_response': e.body_response,
		'practice_type': e.practice_type,
		'result_intensity': e.result_intensity,
		'notes': e.notes,
		'created_at': e.created_at.isoformat(),
	} for e in entries]
	return JsonResponse({'success': True, 'data': data})


@csrf_exempt
@require_login
def api_self_compassion_create(request):
	"""Create a self-compassion entry."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)
	
	data = json.loads(request.body)
	entry = SelfCompassion.objects.create(
		user=request.user,
		situation=data.get('situation', ''),
		self_criticism_before=int(data.get('self_criticism_before', 5)),
		self_compassion_message=data.get('self_compassion_message', ''),
		compassion_intensity=int(data.get('compassion_intensity', 5)),
		body_response=data.get('body_response', ''),
		practice_type=data.get('practice_type', 'affirmation'),
		result_intensity=int(data.get('result_intensity', 5)),
		notes=data.get('notes', '')
	)
	return JsonResponse({'success': True, 'data': {'id': entry.id}})


@csrf_exempt
@require_login
def api_self_compassion_update(request, entry_id):
	"""Update a self-compassion entry."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)
	
	try:
		entry = SelfCompassion.objects.get(id=entry_id, user=request.user)
	except SelfCompassion.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)
	
	data = json.loads(request.body)
	entry.situation = data.get('situation', entry.situation)
	entry.self_criticism_before = int(data.get('self_criticism_before', entry.self_criticism_before))
	entry.self_compassion_message = data.get('self_compassion_message', entry.self_compassion_message)
	entry.compassion_intensity = int(data.get('compassion_intensity', entry.compassion_intensity))
	entry.body_response = data.get('body_response', entry.body_response)
	entry.practice_type = data.get('practice_type', entry.practice_type)
	entry.result_intensity = int(data.get('result_intensity', entry.result_intensity))
	entry.notes = data.get('notes', entry.notes)
	entry.save()
	return JsonResponse({'success': True})


@csrf_exempt
@require_login
def api_self_compassion_delete(request, entry_id):
	"""Delete a self-compassion entry."""
	if request.method not in ('POST', 'DELETE'):
		return JsonResponse({'error': 'POST or DELETE required'}, status=405)
	
	try:
		entry = SelfCompassion.objects.get(id=entry_id, user=request.user)
	except SelfCompassion.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)
	
	entry.delete()
	return JsonResponse({'success': True})


# ==================== POSITIVE SELF-TALK VIEWS ====================

@login_required
def positive_self_talk_page(request):
	"""Render positive self-talk page."""
	return render(request, 'positive_self_talk.html')


@csrf_exempt
@require_login
def api_positive_self_talk_list(request):
	"""Get user's positive self-talk entries."""
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)
	
	entries = PositiveSelfTalk.objects.filter(user=request.user)
	data = [{
		'id': e.id,
		'negative_thought': e.negative_thought,
		'negative_intensity': e.negative_intensity,
		'positive_replacement': e.positive_replacement,
		'positive_intensity': e.positive_intensity,
		'belief_confidence': e.belief_confidence,
		'context': e.context,
		'practice_frequency': e.practice_frequency,
		'notes': e.notes,
		'created_at': e.created_at.isoformat(),
	} for e in entries]
	return JsonResponse({'success': True, 'data': data})


@csrf_exempt
@require_login
def api_positive_self_talk_create(request):
	"""Create a positive self-talk entry."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)
	
	data = json.loads(request.body)
	entry = PositiveSelfTalk.objects.create(
		user=request.user,
		negative_thought=data.get('negative_thought', ''),
		negative_intensity=int(data.get('negative_intensity', 5)),
		positive_replacement=data.get('positive_replacement', ''),
		positive_intensity=int(data.get('positive_intensity', 5)),
		belief_confidence=int(data.get('belief_confidence', 5)),
		context=data.get('context', ''),
		practice_frequency=data.get('practice_frequency', 'as_needed'),
		notes=data.get('notes', '')
	)
	return JsonResponse({'success': True, 'data': {'id': entry.id}})


@csrf_exempt
@require_login
def api_positive_self_talk_update(request, entry_id):
	"""Update a positive self-talk entry."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)
	
	try:
		entry = PositiveSelfTalk.objects.get(id=entry_id, user=request.user)
	except PositiveSelfTalk.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)
	
	data = json.loads(request.body)
	entry.negative_thought = data.get('negative_thought', entry.negative_thought)
	entry.negative_intensity = int(data.get('negative_intensity', entry.negative_intensity))
	entry.positive_replacement = data.get('positive_replacement', entry.positive_replacement)
	entry.positive_intensity = int(data.get('positive_intensity', entry.positive_intensity))
	entry.belief_confidence = int(data.get('belief_confidence', entry.belief_confidence))
	entry.context = data.get('context', entry.context)
	entry.practice_frequency = data.get('practice_frequency', entry.practice_frequency)
	entry.notes = data.get('notes', entry.notes)
	entry.save()
	return JsonResponse({'success': True})


@csrf_exempt
@require_login
def api_positive_self_talk_delete(request, entry_id):
	"""Delete a positive self-talk entry."""
	if request.method not in ('POST', 'DELETE'):
		return JsonResponse({'error': 'POST or DELETE required'}, status=405)
	
	try:
		entry = PositiveSelfTalk.objects.get(id=entry_id, user=request.user)
	except PositiveSelfTalk.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)
	
	entry.delete()
	return JsonResponse({'success': True})


# ==================== RECOVERY PLAN VIEWS ====================

@login_required
def recovery_plan_page(request):
	"""Render recovery plan page."""
	return render(request, 'recovery_plan.html')


@csrf_exempt
@require_login
def api_recovery_plan_list(request):
	"""Get user's recovery plans."""
	if request.method != 'GET':
		return JsonResponse({'error': 'GET required'}, status=405)
	
	entries = RecoveryPlan.objects.filter(user=request.user)
	data = [{
		'id': e.id,
		'setback_description': e.setback_description,
		'emotional_state': e.emotional_state,
		'triggers': e.triggers,
		'coping_actions': e.coping_actions,
		'support_contacts': e.support_contacts,
		'next_steps': e.next_steps,
		'confidence': e.confidence,
		'created_at': e.created_at.isoformat(),
	} for e in entries]
	return JsonResponse({'success': True, 'data': data})


@csrf_exempt
@require_login
def api_recovery_plan_create(request):
	"""Create a recovery plan."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)
	
	data = json.loads(request.body)
	
	def parse_json_list(value):
		if isinstance(value, list):
			return value
		if isinstance(value, str):
			return [s.strip() for s in value.split(',') if s.strip()]
		return []
	
	entry = RecoveryPlan.objects.create(
		user=request.user,
		setback_description=data.get('setback_description', ''),
		emotional_state=int(data.get('emotional_state', 5)),
		triggers=parse_json_list(data.get('triggers', [])),
		coping_actions=parse_json_list(data.get('coping_actions', [])),
		support_contacts=parse_json_list(data.get('support_contacts', [])),
		next_steps=parse_json_list(data.get('next_steps', [])),
		confidence=int(data.get('confidence', 5))
	)
	return JsonResponse({'success': True, 'data': {'id': entry.id}})


@csrf_exempt
@require_login
def api_recovery_plan_update(request, entry_id):
	"""Update a recovery plan."""
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)
	
	try:
		entry = RecoveryPlan.objects.get(id=entry_id, user=request.user)
	except RecoveryPlan.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)
	
	data = json.loads(request.body)
	
	def parse_json_list(value):
		if isinstance(value, list):
			return value
		if isinstance(value, str):
			return [s.strip() for s in value.split(',') if s.strip()]
		return []
	
	entry.setback_description = data.get('setback_description', entry.setback_description)
	entry.emotional_state = int(data.get('emotional_state', entry.emotional_state))
	entry.triggers = parse_json_list(data.get('triggers', entry.triggers))
	entry.coping_actions = parse_json_list(data.get('coping_actions', entry.coping_actions))
	entry.support_contacts = parse_json_list(data.get('support_contacts', entry.support_contacts))
	entry.next_steps = parse_json_list(data.get('next_steps', entry.next_steps))
	entry.confidence = int(data.get('confidence', entry.confidence))
	entry.save()
	return JsonResponse({'success': True})


@csrf_exempt
@require_login
def api_recovery_plan_delete(request, entry_id):
	"""Delete a recovery plan."""
	if request.method not in ('POST', 'DELETE'):
		return JsonResponse({'error': 'POST or DELETE required'}, status=405)
	
	try:
		entry = RecoveryPlan.objects.get(id=entry_id, user=request.user)
	except RecoveryPlan.DoesNotExist:
		return JsonResponse({'success': False, 'message': 'Not found.'}, status=404)
	
	entry.delete()
	return JsonResponse({'success': True})


# === HELPER FUNCTIONS ===


# === MOOD CONTENT API ===

def serialize_mood(mood):
	"""Convert Mood object to JSON-serializable dict."""
	return {
		'id': mood.id,
		'mood_type': mood.mood_type,
		'display_name': mood.display_name,
		'emoji': mood.emoji,
		'color': mood.color,
		'description': mood.description,
		'tips': mood.tips,
		'recommended_activities': mood.recommended_activities,
	}


def serialize_mood_content(content):
	"""Convert MoodContent object to JSON-serializable dict."""
	return {
		'id': content.id,
		'title': content.title,
		'description': content.description,
		'content_type': content.content_type,
		'url': content.url,
		'duration_minutes': content.duration_minutes,
		'difficulty': content.difficulty,
		'author': content.author,
		'image_url': content.image_url,
		'tags': content.tags,
		'is_featured': content.is_featured,
	}


@csrf_exempt
@require_http_methods(['GET'])
def api_moods(request):
	"""Get all available moods."""
	from .models import Mood
	
	moods = Mood.objects.all()
	return JsonResponse({
		'success': True,
		'data': [serialize_mood(mood) for mood in moods]
	})


@csrf_exempt
@require_http_methods(['GET'])
def api_mood_detail(request, mood_id):
	"""Get mood details by ID."""
	from .models import Mood
	
	try:
		mood = Mood.objects.get(id=mood_id)
		return JsonResponse({
			'success': True,
			'data': serialize_mood(mood)
		})
	except Mood.DoesNotExist:
		return JsonResponse({
			'success': False,
			'error': 'Mood not found'
		}, status=404)


@csrf_exempt
@require_http_methods(['GET'])
def api_mood_content(request, mood_id):
	"""Get content recommendations for a specific mood."""
	from .models import Mood, MoodContent
	
	try:
		mood = Mood.objects.get(id=mood_id)
		contents = MoodContent.objects.filter(mood=mood).order_by('-is_featured', 'order')
		
		return JsonResponse({
			'success': True,
			'mood': serialize_mood(mood),
			'contents': [serialize_mood_content(content) for content in contents]
		})
	except Mood.DoesNotExist:
		return JsonResponse({
			'success': False,
			'error': 'Mood not found'
		}, status=404)


@csrf_exempt
@require_http_methods(['GET'])
def api_mood_by_type(request, mood_type):
	"""Get mood and content by mood type string (e.g., 'stressed', 'anxious')."""
	from .models import Mood, MoodContent
	
	try:
		mood = Mood.objects.get(mood_type=mood_type)
		contents = MoodContent.objects.filter(mood=mood).order_by('-is_featured', 'order')
		
		return JsonResponse({
			'success': True,
			'mood': serialize_mood(mood),
			'contents': [serialize_mood_content(content) for content in contents]
		})
	except Mood.DoesNotExist:
		return JsonResponse({
			'success': False,
			'error': f'Mood type "{mood_type}" not found'
		}, status=404)


@csrf_exempt
@require_login
@require_http_methods(['POST'])
def api_mood_checkin(request):
	"""Create a new mood check-in entry for the user."""
	from .models import Mood, MoodCheckIn
	
	try:
		data = json.loads(request.body)
		mood_type = data.get('mood_type')
		
		try:
			mood = Mood.objects.get(mood_type=mood_type)
		except Mood.DoesNotExist:
			return JsonResponse({
				'success': False,
				'error': f'Invalid mood type: {mood_type}'
			}, status=400)
		
		checkin = MoodCheckIn.objects.create(
			user=request.user,
			mood=mood,
			wellness_score=data.get('wellness_score', 50),
			note=data.get('notes', ''),
			triggers=data.get('triggers', [])
		)
		
		return JsonResponse({
			'success': True,
			'message': 'Mood check-in recorded successfully',
			'checkin_id': checkin.id
		})
	except json.JSONDecodeError:
		return JsonResponse({
			'success': False,
			'error': 'Invalid JSON'
		}, status=400)


@csrf_exempt
@require_login
@require_http_methods(['GET'])
def api_mood_history(request):
	"""Get user's mood check-in history."""
	from .models import MoodCheckIn
	
	limit = int(request.GET.get('limit', 30))
	checkins = MoodCheckIn.objects.filter(user=request.user)[:limit]
	
	return JsonResponse({
		'success': True,
		'data': [
			{
				'id': c.id,
				'mood': c.mood.display_name if c.mood else 'Unknown',
				'mood_type': c.mood.mood_type if c.mood else '',
				'wellness_score': c.wellness_score,
				'note': c.note,
				'triggers': c.triggers,
				'created_at': c.created_at.isoformat(),
			}
			for c in checkins
		]
	})


