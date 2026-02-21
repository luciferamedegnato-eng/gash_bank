"""
Django management command to repair existing admin users.
Sets the correct role for all superusers.
Usage: python manage.py fix_admin_roles
"""

from django.core.management.base import BaseCommand, CommandError
from bank_app.models import User


class Command(BaseCommand):
    help = 'Fixes admin roles for all superusers'

    def handle(self, *args, **options):
        # Find all superusers
        superusers = User.objects.filter(is_superuser=True)
        
        if not superusers.exists():
            self.stdout.write(
                self.style.WARNING('No superusers found in the database.')
            )
            return
        
        self.stdout.write(f'Found {superusers.count()} superuser(s).\n')
        
        fixed_count = 0
        already_correct_count = 0
        
        for user in superusers:
            old_role = user.role
            user.role = User.ROLE_ADMIN
            user.is_staff = True
            user.save()
            
            if old_role != User.ROLE_ADMIN:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✓ Fixed: {user.email} (was: {old_role}, now: {user.role})'
                    )
                )
                fixed_count += 1
            else:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✓ Already correct: {user.email} (role: {user.role})'
                    )
                )
                already_correct_count += 1
        
        self.stdout.write('')
        self.stdout.write(
            self.style.SUCCESS(f'Summary:')
        )
        self.stdout.write(
            self.style.SUCCESS(f'  - Fixed: {fixed_count}')
        )
        self.stdout.write(
            self.style.SUCCESS(f'  - Already correct: {already_correct_count}')
        )
        self.stdout.write(
            self.style.SUCCESS(f'  - Total: {fixed_count + already_correct_count}')
        )

