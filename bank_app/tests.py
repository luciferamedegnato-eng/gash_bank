from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import Customer, Account, Loan, Employee, Transaction

User = get_user_model()

class BankAppTests(TestCase):

    def setUp(self):
        # Create a customer user
        self.customer_user = User.objects.create_user(
            email='customer@example.com',
            password='testpassword123',
            first_name='Test',
            last_name='Customer',
            role=User.ROLE_CUSTOMER
        )
        self.customer = Customer.objects.create(
            user=self.customer_user,
            occupation='Tester',
            annual_income=50000.00
        )
        
        # Create an employee user
        self.employee_user = User.objects.create_user(
            email='employee@example.com',
            password='employeepassword123',
            first_name='Test',
            last_name='Employee',
            role=User.ROLE_EMPLOYEE
        )
        self.employee = Employee.objects.create(
            user=self.employee_user,
            department='loans',
            designation='officer'
        )

    def test_customer_creation(self):
        """Test that customer is correctly linked to user"""
        self.assertEqual(self.customer.user.email, 'customer@example.com')
        self.assertTrue(self.customer.customer_id.startswith('CUST'))

    def test_account_creation(self):
        """Test account creation and initial balance"""
        account = Account.objects.create(
            customer=self.customer,
            account_type='savings',
            balance=1000.00
        )
        self.assertEqual(account.balance, 1000.00)
        self.assertEqual(account.customer, self.customer)
        self.assertTrue(account.account_number)

    def test_deposit_and_withdrawal(self):
        """Test deposit and withdrawal functionality"""
        account = Account.objects.create(
            customer=self.customer,
            balance=100.00
        )
        account.deposit(50.00)
        self.assertEqual(account.balance, 150.00)
        
        account.withdraw(30.00)
        self.assertEqual(account.balance, 120.00)

    def test_loan_creation_and_emi(self):
        """Test loan creation and automatic EMI calculation"""
        loan = Loan.objects.create(
            customer=self.customer,
            loan_type='personal',
            principal_amount=10000.00,
            interest_rate=5.0,
            tenure_months=12
        )
        self.assertTrue(loan.loan_id.startswith('LOAN'))
        self.assertEqual(loan.status, 'pending')
        # Check EMI calculation (approximate)
        # EMI = P * r * (1+r)^n / ((1+r)^n - 1)
        # r = 5/12/100 = 0.0041666...
        # n = 12
        # Expected EMI around 856.07
        self.assertAlmostEqual(float(loan.emi_amount), 856.07, delta=1.0)

    def test_employee_creation(self):
        """Test employee creation"""
        self.assertEqual(self.employee.user.email, 'employee@example.com')
        self.assertTrue(self.employee.employee_id.startswith('EMP'))
        self.assertEqual(self.employee.department, 'loans')
