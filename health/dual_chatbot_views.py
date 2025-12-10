"""
Unified Dual-Purpose Chatbot API Views
Handles both medical emergency and mental health queries with free AI and rule-based fallback.
"""

from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
import json
from datetime import datetime
import logging

from .models import (
    ChatMessage, ConversationSession, UserProfile,
    MedicalEmergency, MedicalConditionTracking, FirstAidHistory, MoodCheckIn,
    DualChatSession, DualChatMessage, MentalHealthResource
)
from .medical_emergency_engine import process_medical_emergency
from .mental_health_engine import process_mental_health_query
from .free_ai_service import process_free_ai_message

logger = logging.getLogger(__name__)


def try_free_ai_response(message: str, chat_type: str):
    """Attempt to get response from free AI; return dict or None on failure."""
    try:
        result = process_free_ai_message(message, chat_type)
        logger.info(f"Free AI succeeded for {chat_type}")
        return result
    except Exception as e:
        logger.warning(f"Free AI failed for {chat_type}: {e}")
        return None


def get_fallback_response(message: str, chat_type: str):
    """Get response from rule-based engines."""
    if chat_type == 'medical':
        return process_medical_emergency(message)
    else:
        return process_mental_health_query(message)


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def api_dual_chat(request):
    """
    Unified endpoint for both medical emergency and mental health chatbot.
    
    Request body:
    {
        "message": "user's message",
        "chat_type": "medical" | "mental_health",
        "mood": "optional mood",
        "include_history": true
    }
    
    Response includes ai_source ('free_ai' or 'rules'), emergency flags, etc.
    """
    try:
        data = json.loads(request.body)
        message = data.get('message', '').strip()
        chat_type = data.get('chat_type', 'mental_health')
        user_mood = data.get('mood', 'neutral')
        include_history = data.get('include_history', True)
        
        if not message:
            return JsonResponse({'error': 'Message is required'}, status=400)
        
        # Get user history for context
        user_history = []
        if include_history:
            recent = ChatMessage.objects.filter(user=request.user).order_by('-created_at')[:10]
            user_history = [
                {'message': m.message, 'reply': m.reply, 'sentiment': m.user_sentiment}
                for m in reversed(recent)
            ]
        
        # Try free AI first; fallback to rule-based engine
        ai_result = try_free_ai_response(message, chat_type)
        if ai_result is None:
            ai_result = get_fallback_response(message, chat_type)
            ai_result['ai_source'] = 'rules'
        
        # Ensure ai_source is set
        if 'ai_source' not in ai_result:
            ai_result['ai_source'] = 'rules'
        
        # Get or create DualChatSession
        dual_session = DualChatSession.objects.filter(
            user=request.user, is_active=True
        ).first()
        
        if not dual_session:
            dual_session = DualChatSession.objects.create(
                user=request.user,
                title=f"{chat_type.title()} Chat Session",
                session_type='medical' if chat_type == 'medical' else 'mental_health'
            )
        
        # Get or create ConversationSession for backward compatibility
        conv_session = ConversationSession.objects.filter(
            user=request.user, is_active=True, primary_topic=chat_type
        ).first()
        
        if not conv_session:
            conv_session = ConversationSession.objects.create(
                user=request.user,
                title=f"{chat_type.title()} Chat Session",
                primary_topic=chat_type
            )
        
        # Determine emergency flags
        is_emergency = ai_result.get('requires_911', False) or ai_result.get('requires_crisis_support', False)
        requires_911 = ai_result.get('requires_911', False)
        
        # Save to DualChatMessage
        dual_msg = DualChatMessage.objects.create(
            user=request.user,
            session=dual_session,
            direction='in',
            message=message,
            reply=ai_result.get('response', ''),
            is_emergency=is_emergency,
            requires_911=requires_911,
            ai_source=ai_result.get('ai_source', 'rules'),
            metadata={
                'chat_type': chat_type,
                'severity': ai_result.get('severity_level') or ai_result.get('risk_level'),
                'conditions': ai_result.get('identified_conditions', []),
            }
        )
        
        # Also save to ChatMessage for backward compatibility
        response_type = ai_result.get('severity_level') or ai_result.get('risk_level') or 'info'
        ChatMessage.objects.create(
            user=request.user,
            session=conv_session,
            message=message,
            reply=ai_result.get('response', ''),
            user_sentiment=ai_result.get('sentiment', 'neutral'),
            mood_before=user_mood,
            context_keywords=ai_result.get('keywords', ai_result.get('identified_conditions', [])),
            response_type=response_type,
        )
        
        # Save medical emergency if critical
        if chat_type == 'medical' and requires_911:
            MedicalEmergency.objects.create(
                user=request.user,
                description=message,
                severity=ai_result.get('severity_level', 'critical'),
                category=ai_result.get('severity_category', 'unknown'),
                keywords=ai_result.get('keywords', []),
                action_taken=ai_result.get('action', ''),
                emergency_services_called=False,
            )
        
        # Update session
        dual_session.total_messages += 1
        dual_session.save()
        
        # Build response
        response_data = {
            'success': True,
            'chat_type': chat_type,
            'response': ai_result.get('response', ''),
            'message_id': dual_msg.id,
            'session_id': dual_session.id,
            'ai_source': ai_result.get('ai_source', 'rules'),
            'timestamp': datetime.now().isoformat(),
        }
        
        # Add chat-type-specific data
        if chat_type == 'medical':
            response_data.update({
                'severity': ai_result.get('severity_level'),
                'requires_911': requires_911,
                'first_aid': ai_result.get('first_aid', {}),
                'action': ai_result.get('action', ''),
            })
        else:
            response_data.update({
                'risk_level': ai_result.get('risk_level'),
                'conditions': ai_result.get('identified_conditions', []),
                'coping_strategies': ai_result.get('coping_strategies', []),
                'requires_crisis_support': ai_result.get('requires_crisis_support', False),
            })
        
        return JsonResponse(response_data)
        
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        logger.exception('api_dual_chat error')
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_http_methods(["GET"])
def api_chat_history(request):
    """Get chat history for user."""
    try:
        chat_type = request.GET.get('type', 'all')
        limit = int(request.GET.get('limit', 50))
        
        messages = DualChatMessage.objects.filter(
            user=request.user, direction='out'
        ).order_by('-created_at')[:limit]
        
        history = [
            {
                'id': msg.id,
                'message': msg.message,
                'reply': msg.reply,
                'is_emergency': msg.is_emergency,
                'ai_source': msg.ai_source,
                'timestamp': msg.created_at.isoformat(),
            }
            for msg in messages
        ]
        
        return JsonResponse({
            'success': True,
            'history': history,
            'count': len(history)
        })
        
    except Exception as e:
        logger.exception('api_chat_history error')
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_http_methods(["GET"])
def api_medical_emergencies(request):
    """Get user's medical emergency history."""
    try:
        emergencies = MedicalEmergency.objects.filter(
            user=request.user
        ).order_by('-created_at')[:20]
        
        data = [
            {
                'id': e.id,
                'description': e.description,
                'severity': e.severity,
                'category': e.category,
                'date': e.created_at.isoformat(),
            }
            for e in emergencies
        ]
        
        return JsonResponse({
            'success': True,
            'emergencies': data,
            'count': len(data)
        })
        
    except Exception as e:
        logger.exception('api_medical_emergencies error')
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_http_methods(["GET", "POST"])
def api_medical_conditions(request):
    """Get or create user medical conditions."""
    try:
        if request.method == 'GET':
            conditions = MedicalConditionTracking.objects.filter(
                user=request.user
            ).order_by('-updated_at')
            
            data = [
                {
                    'id': c.id,
                    'condition': c.condition,
                    'medications': c.current_medications,
                    'allergies': c.allergies,
                }
                for c in conditions
            ]
            
            return JsonResponse({
                'success': True,
                'conditions': data,
                'count': len(data)
            })
        
        elif request.method == 'POST':
            data = json.loads(request.body)
            condition = MedicalConditionTracking.objects.create(
                user=request.user,
                condition=data.get('condition'),
                diagnosis_date=data.get('diagnosis_date'),
                description=data.get('description', ''),
                current_medications=data.get('medications', []),
                allergies=data.get('allergies', []),
            )
            
            return JsonResponse({
                'success': True,
                'condition_id': condition.id,
                'message': 'Condition recorded'
            })
            
    except Exception as e:
        logger.exception('api_medical_conditions error')
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_http_methods(["GET"])
def api_mental_health_resources(request):
    """Get mental health resources (crisis lines, therapy, self-help, etc.)."""
    try:
        resource_type = request.GET.get('type', None)
        
        query = MentalHealthResource.objects.filter(is_public=True)
        
        if resource_type:
            query = query.filter(resource_type=resource_type)
        
        resources = query.order_by('resource_type', 'title')[:50]
        
        data = [
            {
                'id': r.id,
                'title': r.title,
                'resource_type': r.resource_type,
                'description': r.description,
                'url': r.url,
                'contact': r.contact,
                'tags': r.tags,
            }
            for r in resources
        ]
        
        return JsonResponse({
            'success': True,
            'resources': data,
            'count': len(data)
        })
        
    except Exception as e:
        logger.exception('api_mental_health_resources error')
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_http_methods(["GET"])
def api_wellness_dashboard(request):
    """Get comprehensive wellness dashboard data."""
    try:
        profile = UserProfile.objects.get(user=request.user)
        
        # Recent messages
        recent = DualChatMessage.objects.filter(
            user=request.user, direction='out'
        ).order_by('-created_at')[:5]
        
        # Medical emergencies this month
        from django.utils import timezone
        month_ago = timezone.now() - timezone.timedelta(days=30)
        emergencies_month = MedicalEmergency.objects.filter(
            user=request.user,
            created_at__gte=month_ago
        ).count()
        
        # Mood trend
        mood_checkins = MoodCheckIn.objects.filter(
            user=request.user
        ).order_by('-created_at')[:7]
        
        return JsonResponse({
            'success': True,
            'wellness': {
                'mood': profile.mood,
                'wellness_score': profile.wellness_score,
                'last_update': profile.last_mood_update.isoformat(),
            },
            'medical_alerts_this_month': emergencies_month,
            'recent_chats': len(recent),
            'mood_history': [
                {
                    'mood': m.mood,
                    'score': m.wellness_score,
                    'date': m.created_at.isoformat(),
                }
                for m in mood_checkins
            ]
        })
        
    except Exception as e:
        logger.exception('api_wellness_dashboard error')
        return JsonResponse({'error': str(e)}, status=500)
