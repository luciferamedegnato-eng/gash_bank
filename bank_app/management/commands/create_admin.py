"""
Django management command to create an admin user with proper role.
Usage: python manage.py create_admin
"""

from django.core.management.base import BaseCommand, CommandError
from bank_app.models import User


class Command(BaseCommand):
    help = 'Creates an admin user with proper role (admin)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--email',
            type=str,
            help='Email address for the admin user',
        )
        parser.add_argument(
            '--password',
            type=str,
            help='Password for the admin user',
        )
        parser.add_argument(
            '--first_name',
            type=str,
            help='First name for the admin user',
        )
        parser.add_argument(
            '--last_name',
            type=str,
            help='Last name for the admin user',
        )

    def handle(self, *args, **options):
        email = options['email'] or 'admin@luciferbank.com'
        password = options['password'] or 'admin123'
        first_name = options['first_name'] or 'Admin'
        last_name = options['last_name'] or 'LUCIFER'

        # Check if user with this email already exists
        if User.objects.filter(email=email).exists():
            self.stdout.write(
                self.style.WARNING(f'User with email {email} already exists.')
            )
            # Update the existing user to be an admin
            user = User.objects.get(email=email)
            user.is_staff = True
            user.is_superuser = True
            user.role = User.ROLE_ADMIN
            user.save()
            self.stdout.write(
                self.style.SUCCESS(f'Updated existing user to admin: {email}')
            )
            return

        try:
            user = User.objects.create_superuser(
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                role=User.ROLE_ADMIN
            )
            self.stdout.write(
                self.style.SUCCESS(f'Successfully created admin user: {email}')
            )
            self.stdout.write(
                self.style.SUCCESS(f'Role: {user.role}')
            )
            self.stdout.write(
                self.style.SUCCESS(f'is_staff: {user.is_staff}')
            )
            self.stdout.write(
                self.style.SUCCESS(f'is_superuser: {user.is_superuser}')
            )
        except Exception as e:
            raise CommandError(f'Error creating admin user: {e}')

