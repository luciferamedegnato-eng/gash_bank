"""
Models for Bank Management System
Complete database schema with User, Customer, Account, Transaction, Employee, and Notification models
"""

from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class UserManager(BaseUserManager):
    """
    Custom user manager for the User model.
    Provides methods for creating regular users and superusers.
    """
    
    def create_user(self, email, password=None, **extra_fields):
        """
        Create and return a regular user with an email and password.
        """
        if not email:
            raise ValueError(_('The Email field must be set'))
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        """
        Create and return a superuser with an email and password.
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('role', User.ROLE_ADMIN)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))
        
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom User model for the Bank Management System.
    Supports different roles: Admin, Employee, and Customer.
    """
    
    # Role choices
    ROLE_ADMIN = 'admin'
    ROLE_EMPLOYEE = 'employee'
    ROLE_CUSTOMER = 'customer'
    ROLE_CHOICES = [
        (ROLE_ADMIN, _('Administrateur')),
        (ROLE_EMPLOYEE, _('Employé')),
        (ROLE_CUSTOMER, _('Client')),
    ]
    
    # Core fields
    email = models.EmailField(_('email address'), unique=True)
    first_name = models.CharField(_('first name'), max_length=100)
    last_name = models.CharField(_('last name'), max_length=100)
    phone = models.CharField(_('phone number'), max_length=20, blank=True)
    address = models.TextField(_('address'), blank=True)
    date_of_birth = models.DateField(_('date of birth'), null=True, blank=True)
    
    # Role and status fields
    role = models.CharField(
        _('role'),
        max_length=20,
        choices=ROLE_CHOICES,
        default=ROLE_CUSTOMER
    )
    is_active = models.BooleanField(_('active'), default=True)
    is_staff = models.BooleanField(_('staff status'), default=False)
    date_joined = models.DateTimeField(_('date joined'), default=timezone.now)
    last_login = models.DateTimeField(_('last login'), null=True, blank=True)
    
    # Profile fields
    profile_photo = models.ImageField(
        _('profile photo'),
        upload_to='profiles/',
        null=True,
        blank=True
    )
    
    objects = UserManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']
    
    class Meta:
        verbose_name = _('User')
        verbose_name_plural = _('Users')
        ordering = ['-date_joined']
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"
    
    def get_full_name(self):
        """Return the full name of the user."""
        return f"{self.first_name} {self.last_name}"
    
    def get_short_name(self):
        """Return the short name of the user."""
        return self.first_name


class Customer(models.Model):
    """
    Customer model representing bank customers.
    Linked to the User model for authentication.
    """
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='customer',
        limit_choices_to={'role': User.ROLE_CUSTOMER}
    )
    customer_id = models.CharField(_('customer ID'), max_length=20, unique=True)
    occupation = models.CharField(_('occupation'), max_length=100, blank=True)
    annual_income = models.DecimalField(
        _('annual income'),
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    id_proof_type = models.CharField(
        _('ID proof type'),
        max_length=50,
        choices=[
            ('passport', _('Passport')),
            ('national_id', _('National ID')),
            ('drivers_license', _('Driver\'s License')),
        ],
        default='national_id'
    )
    id_proof_number = models.CharField(_('ID proof number'), max_length=50, blank=True)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        verbose_name = _('Customer')
        verbose_name_plural = _('Customers')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.customer_id}"
    
    def save(self, *args, **kwargs):
        """Generate customer_id if not set."""
        if not self.customer_id:
            # Generate customer ID based on timestamp and random
            import random
            timestamp = timezone.now().strftime('%Y%m%d')
            random_num = random.randint(1000, 9999)
            self.customer_id = f"CUST{timestamp}{random_num}"
        super().save(*args, **kwargs)


class Account(models.Model):
    """
    Account model representing bank accounts.
    Each account belongs to a customer.
    """
    
    ACCOUNT_TYPES = [
        ('savings', _('Compte Épargne')),
        ('checking', _('Compte Courant')),
        ('fixed_deposit', _('Dépôt à Terme')),
        ('business', _('Compte Professionnel')),
    ]
    
    STATUS_CHOICES = [
        ('active', _('Actif')),
        ('inactive', _('Inactif')),
        ('frozen', _('Bloqué')),
        ('closed', _('Fermé')),
    ]
    
    account_number = models.CharField(_('account number'), max_length=20, unique=True)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='accounts'
    )
    account_type = models.CharField(
        _('account type'),
        max_length=20,
        choices=ACCOUNT_TYPES,
        default='checking'
    )
    balance = models.DecimalField(
        _('balance'),
        max_digits=15,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0.00)]
    )
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='active'
    )
    currency = models.CharField(_('currency'), max_length=3, default='XAF')
    interest_rate = models.DecimalField(
        _('interest rate'),
        max_digits=5,
        decimal_places=2,
        default=0.00
    )
    opened_at = models.DateTimeField(_('opened at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    notes = models.TextField(_('notes'), blank=True)
    
    class Meta:
        verbose_name = _('Account')
        verbose_name_plural = _('Accounts')
        ordering = ['-opened_at']
    
    def __str__(self):
        return f"{self.account_number} - {self.customer.user.get_full_name()}"
    
    def save(self, *args, **kwargs):
        """Generate account_number if not set."""
        if not self.account_number:
            # Generate account number based on timestamp and random
            timestamp = timezone.now().strftime('%Y%m%d')
            random_num = random.randint(10000, 99999)
            self.account_number = f"{timestamp}{random_num}"
        super().save(*args, **kwargs)
    
    def deposit(self, amount, description=""):
        """
        Deposit money into the account.
        Returns the new balance.
        """
        from .models import Transaction
        self.balance += amount
        self.save()
        
        # Create transaction record
        Transaction.objects.create(
            account=self,
            transaction_type=Transaction.TYPE_DEPOSIT,
            amount=amount,
            balance_after=self.balance,
            description=description or _("Deposit")
        )
        return self.balance
    
    def withdraw(self, amount, description=""):
        """
        Withdraw money from the account.
        Returns the new balance or raises ValueError if insufficient funds.
        """
        from .models import Transaction
        if amount > self.balance:
            raise ValueError(_('Insufficient funds for withdrawal'))
        self.balance -= amount
        self.save()
        
        # Create transaction record
        Transaction.objects.create(
            account=self,
            transaction_type=Transaction.TYPE_WITHDRAWAL,
            amount=amount,
            balance_after=self.balance,
            description=description or _("Withdrawal")
        )
        return self.balance
    
    def transfer(self, amount, target_account, description=""):
        """
        Transfer money to another account.
        Returns the new balance or raises ValueError if insufficient funds.
        """
        from .models import Transaction
        if amount > self.balance:
            raise ValueError(_('Insufficient funds for transfer'))
        
        # Debit from source account
        self.balance -= amount
        self.save()
        
        # Credit to target account
        target_account.balance += amount
        target_account.save()
        
        # Create transaction records
        Transaction.objects.create(
            account=self,
            transaction_type=Transaction.TYPE_TRANSFER,
            amount=amount,
            balance_after=self.balance,
            description=description or f"Transfer to {target_account.account_number}",
            related_account=target_account
        )
        Transaction.objects.create(
            account=target_account,
            transaction_type=Transaction.TYPE_DEPOSIT,
            amount=amount,
            balance_after=target_account.balance,
            description=description or f"Transfer from {self.account_number}",
            related_account=self
        )
        return self.balance


class Transaction(models.Model):
    """
    Transaction model for recording all financial transactions.
    """
    
    TYPE_DEPOSIT = 'deposit'
    TYPE_WITHDRAWAL = 'withdrawal'
    TYPE_TRANSFER = 'transfer'
    TYPE_CHOICES = [
        (TYPE_DEPOSIT, _('Dépôt')),
        (TYPE_WITHDRAWAL, _('Retrait')),
        (TYPE_TRANSFER, _('Virement')),
    ]
    
    STATUS_PENDING = 'pending'
    STATUS_COMPLETED = 'completed'
    STATUS_FAILED = 'failed'
    STATUS_CHOICES = [
        (STATUS_PENDING, _('En attente')),
        (STATUS_COMPLETED, _('Complété')),
        (STATUS_FAILED, _('Échoué')),
    ]
    
    transaction_id = models.CharField(_('transaction ID'), max_length=30, unique=True)
    account = models.ForeignKey(
        Account,
        on_delete=models.CASCADE,
        related_name='transactions'
    )
    transaction_type = models.CharField(
        _('transaction type'),
        max_length=20,
        choices=TYPE_CHOICES
    )
    amount = models.DecimalField(
        _('amount'),
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )
    balance_after = models.DecimalField(_('balance after'), max_digits=15, decimal_places=2)
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_COMPLETED
    )
    description = models.TextField(_('description'), blank=True)
    related_account = models.ForeignKey(
        Account,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='related_transactions',
        verbose_name=_('Related Account')
    )
    processed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='processed_transactions'
    )
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    notes = models.TextField(_('notes'), blank=True)
    
    class Meta:
        verbose_name = _('Transaction')
        verbose_name_plural = _('Transactions')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.transaction_id} - {self.get_transaction_type_display()} - {self.amount}"
    
    def save(self, *args, **kwargs):
        """Generate transaction_id if not set."""
        if not self.transaction_id:
            timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
            import random
            random_num = random.randint(1000, 9999)
            self.transaction_id = f"TXN{timestamp}{random_num}"
        super().save(*args, **kwargs)


class Employee(models.Model):
    """
    Employee model for bank staff.
    Linked to the User model for authentication.
    """
    
    DEPARTMENT_CHOICES = [
        ('management', _('Direction')),
        ('customer_service', _('Service Client')),
        ('accounts', _('Comptabilité')),
        ('loans', _('Prêts')),
        ('it', _('Informatique')),
        ('security', _('Sécurité')),
    ]
    
    DESIGNATION_CHOICES = [
        ('manager', _('Gestionnaire')),
        ('senior_officer', _('Cadre')),
        ('officer', _('Employé')),
        ('teller', _('Guichetier')),
    ]
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='employee',
        limit_choices_to={'role': User.ROLE_EMPLOYEE}
    )
    employee_id = models.CharField(_('employee ID'), max_length=20, unique=True)
    department = models.CharField(
        _('department'),
        max_length=50,
        choices=DEPARTMENT_CHOICES,
        default='customer_service'
    )
    designation = models.CharField(
        _('designation'),
        max_length=50,
        choices=DESIGNATION_CHOICES,
        default='officer'
    )
    salary = models.DecimalField(
        _('salary'),
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    date_of_joining = models.DateField(_('date of joining'), default=timezone.now)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        verbose_name = _('Employee')
        verbose_name_plural = _('Employees')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.employee_id}"
    
    def save(self, *args, **kwargs):
        """Generate employee_id if not set."""
        if not self.employee_id:
            import random
            timestamp = timezone.now().strftime('%Y%m%d')
            random_num = random.randint(1000, 9999)
            self.employee_id = f"EMP{timestamp}{random_num}"
        super().save(*args, **kwargs)


class Notification(models.Model):
    """
    Notification model for sending alerts to users.
    """
    
    TYPE_CHOICES = [
        ('transaction', _('Transaction')),
        ('account', _('Compte')),
        ('system', _('Système')),
        ('security', _('Sécurité')),
    ]
    
    PRIORITY_CHOICES = [
        ('low', _('Bas')),
        ('medium', _('Moyen')),
        ('high', _('Haut')),
        ('urgent', _('Urgent')),
    ]
    
    notification_id = models.CharField(_('notification ID'), max_length=30, unique=True)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    notification_type = models.CharField(
        _('notification type'),
        max_length=20,
        choices=TYPE_CHOICES,
        default='system'
    )
    title = models.CharField(_('title'), max_length=200)
    message = models.TextField(_('message'))
    priority = models.CharField(
        _('priority'),
        max_length=20,
        choices=PRIORITY_CHOICES,
        default='medium'
    )
    is_read = models.BooleanField(_('is read'), default=False)
    read_at = models.DateTimeField(_('read at'), null=True, blank=True)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    
    class Meta:
        verbose_name = _('Notification')
        verbose_name_plural = _('Notifications')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.user.email}"
    
    def save(self, *args, **kwargs):
        """Generate notification_id if not set."""
        if not self.notification_id:
            timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
            import random
            random_num = random.randint(1000, 9999)
            self.notification_id = f"NOTIF{timestamp}{random_num}"
        super().save(*args, **kwargs)
    
    def mark_as_read(self):
        """Mark notification as read."""
        self.is_read = True
        self.read_at = timezone.now()
        self.save()


class Loan(models.Model):
    """
    Loan model for managing customer loans.
    """
    
    STATUS_CHOICES = [
        ('pending', _('En attente')),
        ('approved', _('Approuvé')),
        ('rejected', _('Rejeté')),
        ('active', _('Actif')),
        ('completed', _('Terminé')),
        ('defaulted', _('En défaut')),
    ]
    
    LOAN_TYPES = [
        ('personal', _('Personnel')),
        ('home', _('Immobilier')),
        ('auto', _('Automobile')),
        ('business', _('Professionnel')),
        ('education', _('Éducation')),
    ]
    
    loan_id = models.CharField(_('loan ID'), max_length=20, unique=True)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='loans'
    )
    loan_type = models.CharField(
        _('loan type'),
        max_length=20,
        choices=LOAN_TYPES,
        default='personal'
    )
    principal_amount = models.DecimalField(
        _('principal amount'),
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(1000)]
    )
    interest_rate = models.DecimalField(
        _('interest rate'),
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)]
    )
    tenure_months = models.IntegerField(
        _('tenure (months)'),
        validators=[MinValueValidator(1), MaxValueValidator(360)]
    )
    emi_amount = models.DecimalField(
        _('EMI amount'),
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    rejection_reason = models.TextField(
        _('rejection reason'),
        blank=True,
        null=True,
        help_text=_('Motif de rejet si le prêt est refusé')
    )
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_loans'
    )
    approved_at = models.DateTimeField(_('approved at'), null=True, blank=True)
    disbursement_date = models.DateField(_('disbursement date'), null=True, blank=True)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    notes = models.TextField(_('notes'), blank=True)
    
    class Meta:
        verbose_name = _('Loan')
        verbose_name_plural = _('Loans')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.loan_id} - {self.customer.user.get_full_name()} - {self.principal_amount}"
    
    def save(self, *args, **kwargs):
        """Generate loan_id if not set and calculate EMI."""
        if not self.loan_id:
            import random
            timestamp = timezone.now().strftime('%Y%m%d')
            random_num = random.randint(1000, 9999)
            self.loan_id = f"LOAN{timestamp}{random_num}"
        
        # Calculate EMI if not set
        if self.principal_amount and self.interest_rate and self.tenure_months:
            r = float(self.interest_rate) / 12 / 100  # Monthly interest rate
            n = self.tenure_months
            if r > 0:
                emi = float(self.principal_amount) * r * ((1 + r) ** n) / ((1 + r) ** n - 1)
                self.emi_amount = round(emi, 2)
            else:
                self.emi_amount = float(self.principal_amount) / n
        
        super().save(*args, **kwargs)


# Import random at module level for account number generation
import random


class Ticket(models.Model):
    """
    Support Ticket for customer service.
    """

    STATUS_OPEN = 'open'
    STATUS_PENDING = 'pending'
    STATUS_CLOSED = 'closed'
    STATUS_CHOICES = [
        (STATUS_OPEN, _('Ouvert')),
        (STATUS_PENDING, _('En attente')),
        (STATUS_CLOSED, _('Fermé')),
    ]

    PRIORITY_LOW = 'low'
    PRIORITY_MEDIUM = 'medium'
    PRIORITY_HIGH = 'high'
    PRIORITY_CHOICES = [
        (PRIORITY_LOW, _('Bas')),
        (PRIORITY_MEDIUM, _('Moyen')),
        (PRIORITY_HIGH, _('Haut')),
    ]

    ticket_id = models.CharField(_('ticket ID'), max_length=30, unique=True)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='tickets'
    )
    subject = models.CharField(_('subject'), max_length=200)
    message = models.TextField(_('message'))
    status = models.CharField(_('status'), max_length=20, choices=STATUS_CHOICES, default=STATUS_OPEN)
    priority = models.CharField(_('priority'), max_length=10, choices=PRIORITY_CHOICES, default=PRIORITY_MEDIUM)
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_tickets'
    )
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        verbose_name = _('Ticket')
        verbose_name_plural = _('Tickets')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.ticket_id} - {self.subject}"

    def save(self, *args, **kwargs):
        if not self.ticket_id:
            timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
            random_num = random.randint(1000, 9999)
            self.ticket_id = f"TKT{timestamp}{random_num}"
        super().save(*args, **kwargs)


class TicketReply(models.Model):
    """Replies to support tickets."""

    reply_id = models.CharField(_('reply ID'), max_length=30, unique=True)
    ticket = models.ForeignKey(
        Ticket,
        on_delete=models.CASCADE,
        related_name='replies'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ticket_replies'
    )
    message = models.TextField(_('message'))
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)

    class Meta:
        verbose_name = _('Ticket Reply')
        verbose_name_plural = _('Ticket Replies')
        ordering = ['created_at']

    def __str__(self):
        return f"{self.reply_id} - {self.ticket.ticket_id}"

    def save(self, *args, **kwargs):
        if not self.reply_id:
            timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
            random_num = random.randint(1000, 9999)
            self.reply_id = f"RPL{timestamp}{random_num}"
        super().save(*args, **kwargs)


class Archive(models.Model):
    """
    Archive model for storing deleted customer data.
    Only admins can access archived records.
    """
    
    archive_id = models.CharField(_('archive ID'), max_length=30, unique=True)
    original_customer_id = models.CharField(_('original customer ID'), max_length=20)
    customer_name = models.CharField(_('customer name'), max_length=200)
    customer_email = models.EmailField(_('customer email'))
    customer_phone = models.CharField(_('customer phone'), max_length=20, blank=True)
    customer_address = models.TextField(_('customer address'), blank=True)
    occupation = models.CharField(_('occupation'), max_length=100, blank=True)
    annual_income = models.DecimalField(
        _('annual income'),
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    id_proof_type = models.CharField(_('ID proof type'), max_length=50, blank=True)
    id_proof_number = models.CharField(_('ID proof number'), max_length=50, blank=True)
    
    # Account information (stored as JSON-like text)
    accounts_info = models.TextField(_('accounts info'), blank=True, help_text=_('JSON serialized accounts data'))
    
    # Archive metadata
    archived_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='archived_customers'
    )
    archived_at = models.DateTimeField(_('archived at'), auto_now_add=True)
    archive_reason = models.TextField(_('archive reason'), blank=True)
    
    class Meta:
        verbose_name = _('Archive')
        verbose_name_plural = _('Archives')
        ordering = ['-archived_at']
    
    def __str__(self):
        return f"{self.original_customer_id} - {self.customer_name}"
    
    def save(self, *args, **kwargs):
        """Generate archive_id if not set."""
        if not self.archive_id:
            timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
            random_num = random.randint(1000, 9999)
            self.archive_id = f"ARCH{timestamp}{random_num}"
        super().save(*args, **kwargs)

