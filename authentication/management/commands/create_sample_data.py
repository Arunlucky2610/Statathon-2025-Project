from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from authentication.models import CitizenProfile
import random

User = get_user_model()

class Command(BaseCommand):
    help = 'Create sample citizen data for demonstration'

    def handle(self, *args, **options):
        # Sample data for demonstration
        sample_citizens = [
            {
                'first_name': 'Ravi', 'last_name': 'Kumar', 'mobile': '+919876543210',
                'state': 'MH', 'area_type': 'urban', 'age_group': '26-35', 'gender': 'male',
                'education': 'Graduate', 'occupation': 'Software Engineer'
            },
            {
                'first_name': 'Priya', 'last_name': 'Sharma', 'mobile': '+919876543211',
                'state': 'DL', 'area_type': 'urban', 'age_group': '18-25', 'gender': 'female',
                'education': 'Post Graduate', 'occupation': 'Teacher'
            },
            {
                'first_name': 'Amit', 'last_name': 'Patel', 'mobile': '+919876543212',
                'state': 'GJ', 'area_type': 'rural', 'age_group': '36-45', 'gender': 'male',
                'education': 'High School', 'occupation': 'Farmer'
            },
            {
                'first_name': 'Sunita', 'last_name': 'Singh', 'mobile': '+919876543213',
                'state': 'UP', 'area_type': 'rural', 'age_group': '46-55', 'gender': 'female',
                'education': 'Middle School', 'occupation': 'Homemaker'
            },
            {
                'first_name': 'Rajesh', 'last_name': 'Reddy', 'mobile': '+919876543214',
                'state': 'AP', 'area_type': 'urban', 'age_group': '35-45', 'gender': 'male',
                'education': 'Graduate', 'occupation': 'Business Owner'
            }
        ]
        
        created_count = 0
        for citizen_data in sample_citizens:
            mobile = citizen_data['mobile']
            
            # Check if user already exists
            if not User.objects.filter(mobile_number=mobile).exists():
                # Create user
                user = User.objects.create_user(
                    username=mobile,
                    first_name=citizen_data['first_name'],
                    last_name=citizen_data['last_name'],
                    mobile_number=mobile,
                    user_type='citizen',
                    is_mobile_verified=True
                )
                
                # Create profile
                CitizenProfile.objects.create(
                    user=user,
                    state=citizen_data['state'],
                    area_type=citizen_data['area_type'],
                    age_group=citizen_data['age_group'],
                    gender=citizen_data['gender'],
                    education_level=citizen_data['education'],
                    occupation=citizen_data['occupation']
                )
                
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created citizen: {citizen_data["first_name"]} {citizen_data["last_name"]}')
                )
        
        # Create a government officer for testing
        if not User.objects.filter(government_id='GOV123456').exists():
            gov_user = User.objects.create_user(
                username='GOV123456',
                first_name='Government',
                last_name='Officer',
                email='officer@manasurvey.gov.in',
                government_id='GOV123456',
                user_type='government'
            )
            gov_user.set_password('govpass123')
            gov_user.save()
            
            self.stdout.write(
                self.style.SUCCESS('Created government officer: GOV123456 / govpass123')
            )

        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {created_count} sample citizens and 1 government officer')
        )
