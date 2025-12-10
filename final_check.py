import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AI.settings')
django.setup()

from django.test import Client
import re

client = Client()
response = client.get('/micro-lessons/')
html = response.content.decode('utf-8')

titles = re.findall(r'<h2 class="lesson-title">([^<]+)</h2>', html)
print(f'✅ Total lessons rendered: {len(titles)}')
print('\nFirst 5 lessons:')
for i, title in enumerate(titles[:5], 1):
    print(f'  {i}. {title}')

filter_match = re.search(r'All Lessons \((\d+)\)', html)
if filter_match:
    print(f'\n✅ Filter button count: {filter_match.group(1)}')

if 'Emotional Intelligence 101' in html:
    print('✅ "Emotional Intelligence 101" found in HTML')
if 'Self-Compassion Practice' in html:
    print('✅ "Self-Compassion Practice" found in HTML')
