import random
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth import get_user_model
from bank_app.models import Customer, Account, Transaction, Employee, Loan, Ticket

User = get_user_model()

class Command(BaseCommand):
    help = 'Seeds the database with realistic test data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding data...')
        
        # Create Dummy Employees
        departments = ['management', 'customer_service', 'accounts', 'loans', 'it', 'security']
        for i in range(5):
            email = f'employee{i}@gashbank.com'
            if not User.objects.filter(email=email).exists():
                user = User.objects.create_user(
                    email=email,
                    password='password123',
                    first_name=f'Employee',
                    last_name=f'{i}',
                    role=User.ROLE_EMPLOYEE
                )
                Employee.objects.create(
                    user=user,
                    department=random.choice(departments),
                    designation='officer'
                )
                self.stdout.write(f'Created employee: {email}')

        # Create Dummy Customers and Accounts
        for i in range(20):
            email = f'customer{i}@example.com'
            if not User.objects.filter(email=email).exists():
                user = User.objects.create_user(
                    email=email,
                    password='password123',
                    first_name=f'Customer',
                    last_name=f'{i}',
                    role=User.ROLE_CUSTOMER
                )
                customer = Customer.objects.create(
                    user=user,
                    occupation='Professional',
                    annual_income=random.randint(30000, 100000)
                )
                
                # Create 1-2 accounts for each customer
                for _ in range(random.randint(1, 2)):
                    account_type = random.choice(['savings', 'checking'])
                    account = Account.objects.create(
                        customer=customer,
                        account_type=account_type,
                        balance=Decimal(random.randint(100, 50000)),
                        status='active'
                    )
                    
                    # Create some transactions
                    for _ in range(random.randint(5, 15)):
                        tx_type = random.choice(['deposit', 'withdrawal'])
                        amount = Decimal(random.randint(10, 1000))
                        
                        if tx_type == 'deposit':
                            account.deposit(amount, 'Initial Deposit' if _ == 0 else 'Deposit')
                        elif tx_type == 'withdrawal' and account.balance > amount:
                            account.withdraw(amount, 'ATM Withdrawal')
                
                self.stdout.write(f'Created customer: {email}')

        self.stdout.write(self.style.SUCCESS('Successfully seeded database!'))
