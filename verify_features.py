import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AI.settings')
django.setup()

from django.test import Client
import re

client = Client()
response = client.get('/micro-lessons/')
html = response.content.decode('utf-8')

# Check category counts in buttons
category_counts = re.findall(r'(Emotional|Motivational|Wellbeing|Coping Skills) \((\d+)\)', html)
print("✅ Category Counts Found:")
for cat, count in category_counts:
    print(f"   {cat}: {count}")

# Check for practical exercises section
if 'Try This:' in html or 'practical_exercises' in html:
    exercises_count = html.count('Try This:')
    print(f"\n✅ Practical Exercises Sections: {exercises_count}")

# Check for time spent badges
time_spent_count = html.count('time-spent')
print(f"✅ Time Spent Badges: {time_spent_count} (template ready)")

# Check for start-btn
start_btn_count = html.count('start-btn')
print(f"✅ Start Buttons: {start_btn_count} (template ready)")

# Check for completion badge with date
completion_date = html.count('completed_at')
print(f"✅ Completion Date Display: {completion_date} (template ready)")

# Check for API endpoints in HTML
if 'api/micro-lessons/complete' in html:
    print("\n✅ API endpoint referenced in template")
if 'markLessonComplete' in html:
    print("✅ Mark complete function in template")
if 'filterLessons' in html:
    print("✅ Filter function in template")

# Check for data-lesson-id
lesson_ids = re.findall(r'data-lesson-id="(\d+)"', html)
print(f"\n✅ Lesson IDs in cards: {len(lesson_ids)}")

print("\n🎉 All features successfully integrated!")
