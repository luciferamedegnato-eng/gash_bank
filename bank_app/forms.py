"""
Forms for Bank Management System
All forms for user input validation and processing
"""

from django import forms
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from django.utils.translation import gettext_lazy as _

from .models import Customer, Account, Transaction, Employee, Loan, Ticket, TicketReply

User = get_user_model()


# ==================== Authentication Forms ====================

class UserRegistrationForm(forms.Form):
    """
    Form for user registration.
    """
    email = forms.EmailField(
        label=_('Email'),
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'email@example.com'
        })
    )
    password = forms.CharField(
        label=_('Mot de passe'),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Mot de passe'
        })
    )
    confirm_password = forms.CharField(
        label=_('Confirmer le mot de passe'),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirmer le mot de passe'
        })
    )
    first_name = forms.CharField(
        label=_('Prénom'),
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Prénom'
        })
    )
    last_name = forms.CharField(
        label=_('Nom'),
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nom'
        })
    )
    phone = forms.CharField(
        label=_('Téléphone'),
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Téléphone'
        })
    )
    address = forms.CharField(
        label=_('Adresse'),
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Adresse',
            'rows': 3
        })
    )
    date_of_birth = forms.DateField(
        label=_('Date de naissance'),
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    profile_photo = forms.ImageField(
        label=_('Photo de profil'),
        required=False,
        widget=forms.ClearableFileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*'
        })
    )
    
    # New fields for identity verification
    occupation = forms.CharField(
        label=_('Profession'),
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Votre profession'
        })
    )
    id_proof_type = forms.ChoiceField(
        label=_('Type de pièce d\'identité'),
        choices=[
            ('passport', _('Passeport')),
            ('national_id', _('Carte d\'identité nationale')),
            ('drivers_license', _('Permis de conduire')),
        ],
        required=True,
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    id_proof_number = forms.CharField(
        label=_('Numéro de pièce d\'identité'),
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Numéro de la pièce d\'identité'
        })
    )
    
    def clean_email(self):
        """Validate email is unique."""
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError(_('Cet email est déjà utilisé.'))
        return email
    
    def clean(self):
        """Validate password confirmation."""
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        
        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError(_('Les mots de passe ne correspondent pas.'))
        
        return cleaned_data
    
    def save(self):
        """Create new user and customer."""
        email = self.cleaned_data['email']
        password = self.cleaned_data['password']
        first_name = self.cleaned_data['first_name']
        last_name = self.cleaned_data['last_name']
        phone = self.cleaned_data.get('phone', '')
        address = self.cleaned_data.get('address', '')
        date_of_birth = self.cleaned_data.get('date_of_birth')
        profile_photo = self.cleaned_data.get('profile_photo')
        
        # Create user
        user = User.objects.create_user(
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            address=address,
            date_of_birth=date_of_birth,
            role=User.ROLE_CUSTOMER
        )
        
        # Save profile photo if provided
        if profile_photo:
            user.profile_photo = profile_photo
            user.save()
        
        # Get identity verification fields
        occupation = self.cleaned_data.get('occupation', '')
        id_proof_type = self.cleaned_data.get('id_proof_type', 'national_id')
        id_proof_number = self.cleaned_data.get('id_proof_number', '')
        
        # Create customer with identity verification info
        customer = Customer.objects.create(
            user=user,
            occupation=occupation,
            id_proof_type=id_proof_type,
            id_proof_number=id_proof_number
        )

        # Create a default bank account for the new customer
        try:
            from .models import Account
            Account.objects.create(
                customer=customer,
                account_type='savings',
                balance=0.00,
                status='active',
                currency='XAF'
            )
        except Exception:
            # don't break registration if account creation fails
            pass
        
        return user


# ==================== Customer Forms ====================

class CustomerForm(forms.ModelForm):
    """
    Form for creating and updating customers.
    """
    email = forms.EmailField(
        label=_('Email'),
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'email@example.com'
        })
    )
    first_name = forms.CharField(
        label=_('Prénom'),
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Prénom'
        })
    )
    last_name = forms.CharField(
        label=_('Nom'),
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nom'
        })
    )
    phone = forms.CharField(
        label=_('Téléphone'),
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Téléphone'
        })
    )
    address = forms.CharField(
        label=_('Adresse'),
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Adresse',
            'rows': 3
        })
    )
    date_of_birth = forms.DateField(
        label=_('Date de naissance'),
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    password = forms.CharField(
        label=_('Mot de passe'),
        required=True,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Mot de passe'
        })
    )
    profile_photo = forms.ImageField(
        label=_('Photo de profil'),
        required=False,
        widget=forms.ClearableFileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*'
        })
    )
    
    class Meta:
        model = Customer
        fields = [
            'occupation', 'annual_income', 'id_proof_type', 'id_proof_number'
        ]
        widgets = {
            'occupation': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Profession'
            }),
            'annual_income': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Revenu annuel',
                'step': '0.01'
            }),
            'id_proof_type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'id_proof_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Numéro de pièce d\'identité'
            }),
        }


# ==================== Account Forms ====================

class AccountForm(forms.ModelForm):
    """
    Form for creating bank accounts.
    """
    customer = forms.ModelChoiceField(
        label=_('Client'),
        queryset=Customer.objects.all(),
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    
    class Meta:
        model = Account
        fields = [
            'customer', 'account_type', 'currency', 'interest_rate', 'notes'
        ]
        widgets = {
            'account_type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'currency': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'EUR',
                'maxlength': 3
            }),
            'interest_rate': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Taux d\'intérêt (%)',
                'step': '0.01'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Notes additionnelles',
                'rows': 3
            }),
        }


# ==================== Transaction Forms ====================

class TransactionForm(forms.ModelForm):
    """
    Form for creating transactions.
    """
    class Meta:
        model = Transaction
        fields = ['transaction_type', 'amount', 'description', 'status']
        widgets = {
            'transaction_type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Montant',
                'step': '0.01',
                'min': '0.01'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Description',
                'rows': 3
            }),
            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
        }


class DepositWithdrawalForm(forms.Form):
    """
    Form for deposit and withdrawal transactions.
    """
    amount = forms.DecimalField(
        label=_('Montant'),
        min_value=0.01,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Montant',
            'step': '0.01'
        })
    )
    description = forms.CharField(
        label=_('Description'),
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Description optionnelle',
            'rows': 2
        })
    )


class TransferForm(forms.Form):
    """
    Form for transfer between accounts.
    """
    source_account = forms.ModelChoiceField(
        label=_('Compte source'),
        queryset=None,
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    target_account_number = forms.CharField(
        label=_('Numéro du compte destinataire'),
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Numéro de compte'
        })
    )
    amount = forms.DecimalField(
        label=_('Montant'),
        min_value=0.01,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Montant',
            'step': '0.01'
        })
    )
    description = forms.CharField(
        label=_('Description'),
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Description optionnelle',
            'rows': 2
        })
    )
    
    def __init__(self, *args, **kwargs):
        """Initialize form with dynamic queryset."""
        accounts = kwargs.pop('accounts', None)
        super().__init__(*args, **kwargs)
        if accounts is not None:
            self.fields['source_account'].queryset = accounts
        else:
            self.fields['source_account'].queryset = Account.objects.all()
    
    def clean_amount(self):
        """Validate amount is positive."""
        amount = self.cleaned_data['amount']
        if amount <= 0:
            raise forms.ValidationError(_('Le montant doit être supérieur à 0.'))
        return amount
    
    def clean_target_account_number(self):
        """Validate target account exists."""
        account_number = self.cleaned_data['target_account_number']
        if not Account.objects.filter(account_number=account_number).exists():
            raise forms.ValidationError(_('Compte destinataire non trouvé.'))
        return account_number


# ==================== Employee Forms ====================

class EmployeeForm(forms.ModelForm):
    """
    Form for creating and updating employees.
    """
    email = forms.EmailField(
        label=_('Email'),
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'email@example.com'
        })
    )
    first_name = forms.CharField(
        label=_('Prénom'),
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Prénom'
        })
    )
    last_name = forms.CharField(
        label=_('Nom'),
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nom'
        })
    )
    phone = forms.CharField(
        label=_('Téléphone'),
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Téléphone'
        })
    )
    password = forms.CharField(
        label=_('Mot de passe'),
        required=True,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Mot de passe'
        })
    )
    
    class Meta:
        model = Employee
        fields = [
            'department', 'designation', 'salary', 'date_of_joining'
        ]
        widgets = {
            'department': forms.Select(attrs={
                'class': 'form-control'
            }),
            'designation': forms.Select(attrs={
                'class': 'form-control'
            }),
            'salary': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Salaire',
                'step': '0.01'
            }),
            'date_of_joining': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
        }


# ==================== Loan Forms ====================

class LoanForm(forms.ModelForm):
    """
    Form for creating loans.
    """
    customer = forms.ModelChoiceField(
        label=_('Client'),
        queryset=Customer.objects.all(),
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    
    class Meta:
        model = Loan
        fields = [
            'customer', 'loan_type', 'principal_amount', 'interest_rate',
            'tenure_months', 'notes'
        ]
        widgets = {
            'loan_type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'principal_amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Montant principal',
                'step': '0.01'
            }),
            'interest_rate': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Taux d\'intérêt (%)',
                'step': '0.01'
            }),
            'tenure_months': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Durée en mois',
                'min': '1',
                'max': '360'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Notes additionnelles',
                'rows': 3
            }),
        }
    
    def clean_principal_amount(self):
        """Validate principal amount."""
        amount = self.cleaned_data['principal_amount']
        if amount < 1000:
            raise forms.ValidationError(_('Le montant minimum est de 1000€.'))
        return amount


class LoanApprovalForm(forms.Form):
    """
    Form for approving or rejecting loans.
    """
    ACTION_CHOICES = [
        ('approve', _('Approuver')),
        ('reject', _('Rejeter')),
    ]
    
    action = forms.ChoiceField(
        label=_('Action'),
        choices=ACTION_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    reason = forms.CharField(
        label=_('Motif'),
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Motif de la décision (obligatoire pour le rejet)',
            'rows': 4
        }),
        help_text=_('Obligatoire si vous rejetez le prêt')
    )
    
    def clean(self):
        """Validate that reason is provided for rejection."""
        cleaned_data = super().clean()
        action = cleaned_data.get('action')
        reason = cleaned_data.get('reason')
        
        if action == 'reject' and not reason:
            raise forms.ValidationError({
                'reason': _('Le motif est obligatoire pour rejeter un prêt.')
            })
        return cleaned_data


# ==================== Login Form ====================

class LoginForm(forms.Form):
    """
    Form for user login. Supports both email and customer ID login.
    """
    email = forms.CharField(
        label=_('Email ou ID Client'),
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'email@example.com ou CUST202601010001',
            'autofocus': True
        })
    )
    password = forms.CharField(
        label=_('Mot de passe'),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Mot de passe'
        })
    )
    remember_me = forms.BooleanField(
        label=_('Se souvenir de moi'),
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )


# ==================== Support (Tickets) Forms ====================


class TicketForm(forms.ModelForm):
    """Form for customers to open support tickets."""
    class Meta:
        model = Ticket
        fields = ['subject', 'message', 'priority']
        widgets = {
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Sujet'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Décrivez votre problème', 'rows': 4}),
            'priority': forms.Select(attrs={'class': 'form-control'})
        }


class TicketReplyForm(forms.ModelForm):
    """Form for staff or customers to reply to tickets."""
    class Meta:
        model = TicketReply
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Votre réponse', 'rows': 3})
        }

