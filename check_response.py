import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AI.settings')
django.setup()

from django.test import Client

client = Client()
response = client.get('/micro-lessons/')

# Check response
print(f"Status Code: {response.status_code}")
print(f"Content-Type: {response.get('Content-Type')}")
print(f"Content Length: {len(response.content)}")

# Extract context
if hasattr(response, 'context'):
    if response.context:
        print(f"\nContext variables:")
        for key in response.context:
            value = response.context[key]
            if key == 'lessons_with_progress':
                print(f"  {key}: {len(value)} lessons")
                if value:
                    print(f"    First lesson: {value[0]['lesson'].title}")
            else:
                print(f"  {key}: {value}")

# Check if HTML contains lesson data
if b'Emotional Intelligence 101' in response.content:
    print("\n✅ Lesson data IS in the HTML response!")
else:
    print("\n❌ Lesson data NOT found in HTML response")

# Print first 2000 bytes of response
print("\nHTML Preview (first 2000 chars):")
print(response.content.decode('utf-8')[:2000])
