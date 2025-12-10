"""Test script for dual chatbot API with authentication."""
import os
import django
import json
import requests
from requests.auth import HTTPBasicAuth

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AI.settings')
django.setup()

from django.contrib.auth.models import User
from django.test import Client

# Create a test user if it doesn't exist
user, created = User.objects.get_or_create(
    username='testuser',
    defaults={'email': 'test@example.com'}
)
if created:
    user.set_password('testpass123')
    user.save()
    print(f"Created test user: testuser")
else:
    print(f"Using existing test user: testuser")

# Use Django test client with session authentication
client = Client()
login_success = client.login(username='testuser', password='testpass123')
print(f"Login success: {login_success}")

# Test the dual chat endpoint
print("\n=== Testing Dual Chat API ===")
response = client.post(
    '/api/dual-chat/',
    data=json.dumps({
        'message': 'I have a severe headache',
        'chat_type': 'medical',
        'mood': 'anxious'
    }),
    content_type='application/json'
)

print(f"Status Code: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")

# Test mental health endpoint
print("\n=== Testing Mental Health Chat API ===")
response2 = client.post(
    '/api/dual-chat/',
    data=json.dumps({
        'message': 'I have been feeling very anxious lately',
        'chat_type': 'mental_health',
        'mood': 'anxious'
    }),
    content_type='application/json'
)

print(f"Status Code: {response2.status_code}")
print(f"Response: {json.dumps(response2.json(), indent=2)}")

print("\n✅ Test complete!")
