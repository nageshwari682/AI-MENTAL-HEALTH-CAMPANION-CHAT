import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AI.settings')
django.setup()

from django.test import Client

client = Client()
response = client.get('/micro-lessons/')

html = response.content.decode('utf-8')

# Extract just the lesson cards section
cards_start = html.find('<div class="lessons-grid">')
cards_end = html.find('</div>', html.find('class="no-lessons"'))

if cards_start != -1 and cards_end != -1:
    cards_html = html[cards_start:cards_end+50]
    
    # Find all lesson titles
    import re
    titles = re.findall(r'<h2 class="lesson-title">([^<]+)</h2>', cards_html)
    categories = re.findall(r'data-category="([^"]+)"', cards_html)
    icons = re.findall(r'<div class="lesson-icon">([^<]+)</div>', cards_html)
    durations = re.findall(r'<span class="lesson-duration">⏱️ (\d+) minutes</span>', cards_html)
    
    print(f"Total Lessons Rendered: {len(titles)}\n")
    print("Lesson Details:")
    for i, (title, category, icon, duration) in enumerate(zip(titles, categories, icons, durations), 1):
        print(f"{i}. {title}")
        print(f"   Icon: {icon} | Category: {category} | Duration: {duration} min")
        print()
    
    # Check for total_lessons in filter button
    filter_match = re.search(r'All Lessons \((\d+)\)', html)
    if filter_match:
        print(f"Filter button shows: All Lessons ({filter_match.group(1)})")
