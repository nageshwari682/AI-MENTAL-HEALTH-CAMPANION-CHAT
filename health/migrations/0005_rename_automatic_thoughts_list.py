from django.db import migrations

class Migration(migrations.Migration):
    dependencies = [
        ('health', '0004_alter_moodcheckin_wellness_score_triggerentry'),
    ]

    operations = [
        migrations.RenameField(
            model_name='triggerentry',
            old_name='automatic_thoughts',
            new_name='automatic_thoughts_list',
        ),
    ]
