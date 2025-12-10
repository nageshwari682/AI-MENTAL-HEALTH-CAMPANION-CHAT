"""
API views for accessing backend health data - completely free, no subscriptions
"""

from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
import json
from .backend_data import (
    get_medical_condition, get_mental_health_condition,
    get_all_medical_conditions, get_all_mental_health_conditions,
    get_health_tips, get_all_categories
)

@require_http_methods(["GET"])
def api_medical_conditions(request):
    """Get list of all medical conditions"""
    conditions = get_all_medical_conditions()
    return JsonResponse({'conditions': conditions, 'count': len(conditions)})

@require_http_methods(["GET"])
def api_medical_condition_detail(request, condition_id):
    """Get details of a specific medical condition"""
    condition = get_medical_condition(condition_id)
    if condition:
        return JsonResponse({'condition': condition})
    return JsonResponse({'error': 'Condition not found'}, status=404)

@require_http_methods(["GET"])
def api_mental_health_conditions(request):
    """Get list of all mental health conditions"""
    conditions = get_all_mental_health_conditions()
    return JsonResponse({'conditions': conditions, 'count': len(conditions)})

@require_http_methods(["GET"])
def api_mental_health_condition_detail(request, condition_id):
    """Get details of a specific mental health condition"""
    condition = get_mental_health_condition(condition_id)
    if condition:
        return JsonResponse({'condition': condition})
    return JsonResponse({'error': 'Condition not found'}, status=404)

@require_http_methods(["GET"])
def api_health_tips(request):
    """Get health tips by category"""
    category = request.GET.get('category')
    if category:
        tips = get_health_tips(category)
        return JsonResponse({'category': category, 'tips': tips})
    
    # Return all categories if no specific category requested
    categories = get_all_categories()
    all_tips = {cat: get_health_tips(cat) for cat in categories}
    return JsonResponse({'categories': categories, 'tips': all_tips})

@require_http_methods(["GET"])
def api_health_categories(request):
    """Get all health tip categories"""
    categories = get_all_categories()
    return JsonResponse({'categories': categories, 'count': len(categories)})
