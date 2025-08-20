from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()

class Command(BaseCommand):
    help = 'Set password for the admin user'

    def add_arguments(self, parser):
        parser.add_argument('password', type=str, help='The password to set for admin user')

    def handle(self, *args, **options):
        try:
            admin_user = User.objects.get(username='admin')
            admin_user.set_password(options['password'])
            admin_user.save()
            
            self.stdout.write(
                self.style.SUCCESS(f'Successfully set password for admin user')
            )
        except User.DoesNotExist:
            self.stdout.write(
                self.style.ERROR('Admin user does not exist')
            )
