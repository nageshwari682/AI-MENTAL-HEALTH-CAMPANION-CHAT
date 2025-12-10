import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AI.settings')
django.setup()

from health.models import MicroLesson

lessons = MicroLesson.objects.all()
print(f'Total lessons in database: {lessons.count()}')
for lesson in lessons[:3]:
    print(f'  - {lesson.title}')
    print(f'    Category: {lesson.category}')
    print(f'    Published: {lesson.is_published}')
    print(f'    Key concepts: {lesson.key_concepts}')
    print()
