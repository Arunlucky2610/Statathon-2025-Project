from django.core.management.base import BaseCommand
from surveys.models import Survey

class Command(BaseCommand):
    help = 'Create initial survey questions for Mana-Survey'

    def handle(self, *args, **options):
        # Create sample survey questions
        surveys = [
            {
                'title': 'How satisfied are you with government healthcare services in your area?',
                'description': 'Rate your satisfaction with the quality and accessibility of healthcare services provided by the government.',
                'question_type': 'rating',
                'order': 1
            },
            {
                'title': 'What is the primary source of income for your household?',
                'description': 'Select the main source of income for your family.',
                'question_type': 'choice',
                'choices': ['Agriculture', 'Business', 'Government Job', 'Private Job', 'Daily Wages', 'Pension', 'Other'],
                'order': 2
            },
            {
                'title': 'Do you have access to clean drinking water in your area?',
                'description': 'Indicate whether you have reliable access to clean drinking water.',
                'question_type': 'boolean',
                'order': 3
            },
            {
                'title': 'How would you rate the condition of roads in your locality?',
                'description': 'Rate the quality and condition of roads and transportation infrastructure.',
                'question_type': 'rating',
                'order': 4
            },
            {
                'title': 'What improvements would you like to see in your area?',
                'description': 'Describe the most important improvements you would like to see implemented in your locality.',
                'question_type': 'text',
                'order': 5
            },
            {
                'title': 'Do you feel safe in your neighborhood?',
                'description': 'Indicate your perception of safety and security in your area.',
                'question_type': 'boolean',
                'order': 6
            },
            {
                'title': 'How satisfied are you with the education facilities in your area?',
                'description': 'Rate your satisfaction with schools and educational institutions.',
                'question_type': 'rating',
                'order': 7
            },
            {
                'title': 'What is your primary mode of transportation?',
                'description': 'Select your main method of transportation for daily activities.',
                'question_type': 'choice',
                'choices': ['Walking', 'Bicycle', 'Motorcycle', 'Car', 'Public Transport', 'Auto Rickshaw', 'Other'],
                'order': 8
            },
            {
                'title': 'How often do you face power outages in your area?',
                'description': 'Select the frequency of electricity disruptions in your locality.',
                'question_type': 'choice',
                'choices': ['Never', 'Rarely (1-2 times/month)', 'Sometimes (3-10 times/month)', 'Often (11-20 times/month)', 'Very Often (21+ times/month)'],
                'order': 9
            },
            {
                'title': 'What additional services would you like the government to provide?',
                'description': 'Describe any additional services or facilities you would like the government to offer in your area.',
                'question_type': 'text',
                'order': 10
            }
        ]

        created_count = 0
        for survey_data in surveys:
            survey, created = Survey.objects.get_or_create(
                title=survey_data['title'],
                defaults=survey_data
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created survey: {survey.title}')
                )

        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {created_count} surveys')
        )
