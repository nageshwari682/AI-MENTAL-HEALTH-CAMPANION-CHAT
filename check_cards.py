import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AI.settings')
django.setup()

from django.test import Client

client = Client()
response = client.get('/micro-lessons/')

html = response.content.decode('utf-8')

# Find the lessons grid section
grid_start = html.find('<div class="lessons-grid">')
grid_end = html.find('</div>\n  </div>\n\n  <script>', grid_start)

if grid_start != -1:
    lessons_section = html[grid_start:grid_end+50]
    # Count how many lesson cards
    lesson_count = lessons_section.count('lesson-card')
    print(f"Found {lesson_count} lesson cards in the HTML\n")
    
    # Print first lesson card section
    first_card_start = lessons_section.find('<div class="lesson-card">')
    first_card_end = lessons_section.find('</div>', first_card_start) + 6
    print("First lesson card:")
    print(lessons_section[first_card_start:first_card_end])
