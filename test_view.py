import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AI.settings')
django.setup()

from django.test import RequestFactory
from health.views import micro_lessons
from django.contrib.auth.models import User, AnonymousUser

# Create a fake request
factory = RequestFactory()
request = factory.get('/micro-lessons/')
request.user = AnonymousUser()

# Call the view
response = micro_lessons(request)

# Check the context
print(f"Response status: {response.status_code}")
print(f"Response content length: {len(response.content)} bytes")

# Since response.content is rendered, let's extract context another way
from health.models import MicroLesson
lessons = MicroLesson.objects.filter(is_published=True).order_by('order')
print(f"Direct DB query: {lessons.count()} published lessons")
for lesson in lessons[:3]:
    print(f"  - {lesson.title}")
