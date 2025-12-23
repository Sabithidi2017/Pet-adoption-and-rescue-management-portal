# Generated migration

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('adoptions', '0002_auto_20251203_1335'),
    ]

    operations = [
        migrations.AlterField(
            model_name='report',
            name='species',
            field=models.CharField(
                blank=True,
                choices=[
                    ('dog', 'Dog'),
                    ('cat', 'Cat'),
                    ('rabbit', 'Rabbit'),
                    ('parrot', 'Parrot'),
                    ('hamster', 'Hamster'),
                    ('guinea_pig', 'Guinea Pig'),
                    ('bird', 'Bird'),
                    ('fish', 'Fish'),
                    ('reptile', 'Reptile'),
                    ('other', 'Other'),
                ],
                max_length=50,
            ),
        ),
    ]
