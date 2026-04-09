from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('backend', '0007_task_developer_comment'),
    ]

    operations = [
        migrations.AddField(
            model_name='task',
            name='completion_requested',
            field=models.BooleanField(default=False),
        ),
    ]
