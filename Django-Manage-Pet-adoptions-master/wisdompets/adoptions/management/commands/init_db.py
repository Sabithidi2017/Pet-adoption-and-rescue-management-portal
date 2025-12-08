wfrom django.core.management.base import BaseCommand
from django.core.management import call_command
from django.contrib.auth.models import User
from adoptions.models import Pet, Vaccine
from datetime import datetime
import pytz


class Command(BaseCommand):
    help = 'Initialize the database with migrations and sample data'

    def handle(self, *args, **options):
        self.stdout.write('Running migrations...')
        call_command('migrate', verbosity=1)
        
        self.stdout.write('Creating sample pets...')
        
        # Create some sample pets if they don't exist
        if Pet.objects.count() == 0:
            tz = pytz.UTC
            
            pets_data = [
                {
                    'name': 'Buddy',
                    'breed': 'Golden Retriever',
                    'submitter': 'John Doe',
                    'species': 'Dog',
                    'description': 'Friendly golden retriever, loves to play fetch',
                    'sex': 'M',
                    'age': 3,
                    'submission_date': datetime(2025, 12, 1, tzinfo=tz),
                    'status': 'available',
                },
                {
                    'name': 'Whiskers',
                    'breed': 'Persian',
                    'submitter': 'Jane Smith',
                    'species': 'Cat',
                    'description': 'Fluffy white cat, very calm and affectionate',
                    'sex': 'F',
                    'age': 2,
                    'submission_date': datetime(2025, 12, 2, tzinfo=tz),
                    'status': 'available',
                },
                {
                    'name': 'Max',
                    'breed': 'Labrador',
                    'submitter': 'Bob Johnson',
                    'species': 'Dog',
                    'description': 'Energetic lab, great with kids',
                    'sex': 'M',
                    'age': 1,
                    'submission_date': datetime(2025, 12, 3, tzinfo=tz),
                    'status': 'available',
                },
            ]
            
            for pet_data in pets_data:
                pet = Pet.objects.create(**pet_data)
                self.stdout.write(self.style.SUCCESS(f'Created pet: {pet.name}'))
        
        # Create sample vaccines
        if Vaccine.objects.count() == 0:
            vaccines = ['Rabies', 'DHPP', 'FeLV', 'FIV']
            for vax_name in vaccines:
                Vaccine.objects.create(name=vax_name)
                self.stdout.write(self.style.SUCCESS(f'Created vaccine: {vax_name}'))
        
        # Create a test admin user
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            self.stdout.write(self.style.SUCCESS(f'Created admin user: admin (password: admin123)'))
        
        # Create a test regular user
        if not User.objects.filter(username='testuser').exists():
            user = User.objects.create_user('testuser', 'test@example.com', 'test123')
            self.stdout.write(self.style.SUCCESS(f'Created test user: testuser (password: test123)'))
        
        self.stdout.write(self.style.SUCCESS('Database initialization complete!'))
