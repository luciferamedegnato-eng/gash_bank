"""
Views for Bank Management System
Complete CRUD operations, authentication, transactions, dashboard, and PDF generation
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse, FileResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.template.loader import render_to_string
from django.conf import settings
from django.templatetags.static import static
from django.db import connections
from django.db.migrations.loader import MigrationLoader
from django.utils import timezone
from datetime import datetime
import io

# PDF Generation
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.units import inch

from .models import User, Customer, Account, Transaction, Employee, Notification, Loan, Ticket, TicketReply, Archive
from .forms import (
    UserRegistrationForm, CustomerForm, AccountForm, TransactionForm,
    DepositWithdrawalForm, TransferForm, EmployeeForm, LoanForm,
    TicketForm, TicketReplyForm, LoanApprovalForm
)


# ==================== Home View ====================

def home_view(request):
    """
    Home page view - Landing page for non-authenticated users.
    """
    if request.user.is_authenticated:
        # Redirect to appropriate dashboard based on role
        if request.user.role == User.ROLE_ADMIN:
            return redirect('admin_dashboard')
        elif request.user.role == User.ROLE_EMPLOYEE:
            return redirect('employee_dashboard')
        else:
            return redirect('customer_dashboard')
    
    return render(request, 'home.html')


# ==================== Authentication Views ====================

def login_view(request):
    """
    User login view.
    Handles authentication and redirects based on user role.
    """
    if request.user.is_authenticated:
        return redirect('dashboard')

    from .forms import LoginForm

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = authenticate(request, email=email, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Bienvenue, {user.get_full_name()}!')
                if user.role == User.ROLE_ADMIN:
                    return redirect('admin_dashboard')
                elif user.role == User.ROLE_EMPLOYEE:
                    return redirect('employee_dashboard')
                else:
                    return redirect('customer_dashboard')
            else:
                messages.error(request, 'Email ou mot de passe incorrect.')
    else:
        form = LoginForm()

    # Use standalone template to avoid session issues
    return render(request, 'registration/login_standalone.html', {'form': form})


def logout_view(request):
    """
    User logout view.
    """
    logout(request)
    messages.info(request, 'Vous avez été déconnecté avec succès.')
    return redirect('login')


def register_view(request):
    """
    User registration view for new customers.
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            # Create user and customer
            user = form.save()
            
            # Authenticate and login the user
            authenticated_user = authenticate(request, email=user.email, password=form.cleaned_data['password'])
            if authenticated_user is not None:
                login(request, authenticated_user)
                messages.success(request, 'Votre compte a été créé avec succès. Bienvenue chez GASH BANK!')
                # Redirect directly to customer dashboard
                return redirect('customer_dashboard')
            else:
                # User was created but authentication failed, redirect to login
                messages.info(request, 'Votre compte a été créé. Veuillez vous connecter.')
                return redirect('login')
    else:
        form = UserRegistrationForm()
    
    # Use standalone template to avoid session issues
    return render(request, 'registration/register_standalone.html', {'form': form})


# ==================== Dashboard Views ====================

@login_required
def dashboard_view(request):
    """
    Main dashboard view - redirects to role-specific dashboard.
    """
    if request.user.role == User.ROLE_ADMIN:
        return redirect('admin_dashboard')
    elif request.user.role == User.ROLE_EMPLOYEE:
        return redirect('employee_dashboard')
    else:
        return redirect('customer_dashboard')


@user_passes_test(lambda u: u.is_staff or not u.is_authenticated)
def admin_dashboard(request):
    """
    Admin/Employee dashboard with bank overview statistics.
    """
    # Statistics
    total_customers = Customer.objects.count()
    total_accounts = Account.objects.count()
    total_transactions = Transaction.objects.count()
    total_balance = Account.objects.filter(status='active').aggregate(
        total=models.Sum('balance')
    )['total'] or 0
    
    # Recent transactions
    recent_transactions = Transaction.objects.select_related(
        'account', 'account__customer', 'account__customer__user'
    ).all()[:10]
    
    # Today's transactions
    today = timezone.now().date()
    today_transactions = Transaction.objects.filter(
        created_at__date=today
    ).count()
    
    # Monthly new accounts
    this_month = timezone.now().replace(day=1)
    new_accounts_this_month = Account.objects.filter(
        opened_at__gte=this_month
    ).count()
    
    # Pending loans count
    pending_loans_count = Loan.objects.filter(status='pending').count()
    
    context = {
        'total_customers': total_customers,
        'total_accounts': total_accounts,
        'total_transactions': total_transactions,
        'total_balance': total_balance,
        'recent_transactions': recent_transactions,
        'today_transactions': today_transactions,
        'new_accounts_this_month': new_accounts_this_month,
        'pending_loans_count': pending_loans_count,
    }
    
    return render(request, 'dashboard/admin_dashboard.html', context)


@login_required
@user_passes_test(lambda u: u.role in [User.ROLE_ADMIN, User.ROLE_EMPLOYEE])
def admin_dashboard_stats(request):
    """Return JSON with quick stats for AJAX polling."""
    total_customers = Customer.objects.count()
    total_accounts = Account.objects.count()
    total_transactions = Transaction.objects.count()
    total_balance = Account.objects.filter(status='active').aggregate(
        total=models.Sum('balance')
    )['total'] or 0

    today = timezone.now().date()
    today_transactions = Transaction.objects.filter(
        created_at__date=today
    ).count()

    this_month = timezone.now().replace(day=1)
    new_accounts_this_month = Account.objects.filter(
        opened_at__gte=this_month
    ).count()
    
    pending_loans_count = Loan.objects.filter(status='pending').count()

    data = {
        'total_customers': total_customers,
        'total_accounts': total_accounts,
        'total_transactions': total_transactions,
        'total_balance': float(total_balance),
        'today_transactions': today_transactions,
        'new_accounts_this_month': new_accounts_this_month,
        'pending_loans_count': pending_loans_count,
    }
    return JsonResponse(data)


@login_required
@user_passes_test(lambda u: u.role == User.ROLE_EMPLOYEE)
def employee_dashboard(request):
    """
    Employee dashboard with customer service tools.
    """
    employee = get_object_or_404(Employee, user=request.user)
    
    # Assigned tasks or customer service metrics
    pending_customers = Customer.objects.count()
    
    recent_customers = Customer.objects.select_related('user').order_by('-created_at')[:5]
    
    context = {
        'employee': employee,
        'pending_customers': pending_customers,
        'recent_customers': recent_customers,
    }
    
    return render(request, 'dashboard/employee_dashboard.html', context)


@login_required
@user_passes_test(lambda u: u.role == User.ROLE_CUSTOMER)
def customer_dashboard(request):
    """
    Customer dashboard with account overview.
    """
    customer = get_object_or_404(Customer, user=request.user)
    accounts = Account.objects.filter(
        customer=customer,
        status='active'
    ).order_by('-opened_at')
    
    # Recent transactions across all accounts
    recent_transactions = Transaction.objects.filter(
        account__in=accounts
    ).select_related('account').order_by('-created_at')[:10]
    
    # Total balance
    total_balance = sum(acc.balance for acc in accounts)
    
    context = {
        'customer': customer,
        'accounts': accounts,
        'recent_transactions': recent_transactions,
        'total_balance': total_balance,
    }
    
    return render(request, 'dashboard/customer_dashboard.html', context)


# ==================== Customer Management Views ====================

@login_required
@user_passes_test(lambda u: u.role in [User.ROLE_ADMIN, User.ROLE_EMPLOYEE])
def customer_list(request):
    """
    List all customers with search and pagination.
    """
    customers = Customer.objects.select_related('user').all()
    
    # Search
    search = request.GET.get('search')
    if search:
        customers = customers.filter(
            models.Q(user__first_name__icontains=search) |
            models.Q(user__last_name__icontains=search) |
            models.Q(customer_id__icontains=search) |
            models.Q(user__email__icontains=search)
        )
    
    # Pagination
    paginator = Paginator(customers, 10)
    page = request.GET.get('page')
    customers = paginator.get_page(page)
    
    return render(request, 'customers/customer_list.html', {'customers': customers})


@login_required
@user_passes_test(lambda u: u.role in [User.ROLE_ADMIN, User.ROLE_EMPLOYEE])
def customer_create(request):
    """
    Create a new customer with user account.
    """
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name'],
                phone=form.cleaned_data.get('phone', ''),
                address=form.cleaned_data.get('address', ''),
                date_of_birth=form.cleaned_data.get('date_of_birth'),
                role=User.ROLE_CUSTOMER
            )
            
            customer = form.save(commit=False)
            customer.user = user
            customer.save()
            
            messages.success(request, f'Client {customer.customer_id} créé avec succès.')
            return redirect('customer_list')
    else:
        form = CustomerForm()
    
    return render(request, 'customers/customer_form.html', {'form': form, 'action': 'Créer'})


@login_required
@user_passes_test(lambda u: u.role in [User.ROLE_ADMIN, User.ROLE_EMPLOYEE])
def customer_detail(request, customer_id):
    """
    View customer details and their accounts.
    """
    customer = get_object_or_404(
        Customer.objects.select_related('user'),
        customer_id=customer_id
    )
    accounts = Account.objects.filter(customer=customer)
    
    return render(request, 'customers/customer_detail.html', {
        'customer': customer,
        'accounts': accounts
    })


@login_required
@user_passes_test(lambda u: u.role in [User.ROLE_ADMIN, User.ROLE_EMPLOYEE])
def customer_update(request, customer_id):
    """
    Update customer information.
    """
    customer = get_object_or_404(Customer, customer_id=customer_id)
    user = customer.user
    
    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            # Update user fields
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.phone = form.cleaned_data.get('phone', '')
            user.address = form.cleaned_data.get('address', '')
            user.date_of_birth = form.cleaned_data.get('date_of_birth')
            user.save()
            
            form.save()
            messages.success(request, 'Client mis à jour avec succès.')
            return redirect('customer_detail', customer_id=customer.customer_id)
    else:
        initial = {
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'phone': user.phone,
            'address': user.address,
            'date_of_birth': user.date_of_birth,
        }
        form = CustomerForm(instance=customer, initial=initial)
    
    return render(request, 'customers/customer_form.html', {
        'form': form,
        'action': 'Modifier',
        'customer': customer
    })


@login_required
@user_passes_test(lambda u: u.role == User.ROLE_ADMIN)
def customer_delete(request, customer_id):
    """
    Archive a customer (admin only) - Soft delete that preserves data in archive.
    """
    customer = get_object_or_404(
        Customer.objects.select_related('user'),
        customer_id=customer_id
    )
    
    if request.method == 'POST':
        # Get all accounts info before deletion
        accounts = Account.objects.filter(customer=customer)
        accounts_info = []
        for account in accounts:
            accounts_info.append({
                'account_number': account.account_number,
                'account_type': account.get_account_type_display(),
                'balance': str(account.balance),
                'status': account.get_status_display(),
                'opened_at': account.opened_at.strftime('%d/%m/%Y'),
            })
        
        import json
        accounts_json = json.dumps(accounts_info, ensure_ascii=False)
        
        # Create archive record
        Archive.objects.create(
            original_customer_id=customer.customer_id,
            customer_name=customer.user.get_full_name(),
            customer_email=customer.user.email,
            customer_phone=customer.user.phone,
            customer_address=customer.user.address,
            occupation=customer.occupation,
            annual_income=customer.annual_income,
            id_proof_type=customer.get_id_proof_type_display(),
            id_proof_number=customer.id_proof_number,
            accounts_info=accounts_json,
            archived_by=request.user,
            archive_reason=request.POST.get('reason', 'Suppression par admin')
        )
        
        customer_id_display = customer.customer_id
        customer_name = customer.user.get_full_name()
        
        # Delete the customer (this will cascade to User and Accounts)
        customer.delete()
        
        messages.success(request, f'Client {customer_id_display} ({customer_name}) archivé avec succès.')
        return redirect('customer_list')
    
    return render(request, 'customers/customer_confirm_delete.html', {'customer': customer})


# ==================== Archive Management Views ====================

@login_required
@user_passes_test(lambda u: u.role == User.ROLE_ADMIN)
def archive_list(request):
    """
    List all archived customers (admin only).
    """
    archives = Archive.objects.all()
    
    # Search
    search = request.GET.get('search')
    if search:
        archives = archives.filter(
            models.Q(original_customer_id__icontains=search) |
            models.Q(customer_name__icontains=search) |
            models.Q(customer_email__icontains=search)
        )
    
    # Pagination
    paginator = Paginator(archives, 10)
    page = request.GET.get('page')
    archives = paginator.get_page(page)
    
    return render(request, 'archives/archive_list.html', {'archives': archives})


@login_required
@user_passes_test(lambda u: u.role == User.ROLE_ADMIN)
def archive_detail(request, archive_id):
    """
    View archived customer details (admin only).
    """
    archive = get_object_or_404(Archive, archive_id=archive_id)
    
    # Parse accounts info if available
    import json
    accounts_data = []
    if archive.accounts_info:
        try:
            accounts_data = json.loads(archive.accounts_info)
        except:
            pass
    
    return render(request, 'archives/archive_detail.html', {
        'archive': archive,
        'accounts_data': accounts_data
    })


# ==================== Support (Tickets) Views ====================


@login_required
def ticket_list(request):
    """List tickets: staff see all, customers see their own."""
    if request.user.role in [User.ROLE_ADMIN, User.ROLE_EMPLOYEE]:
        tickets = Ticket.objects.select_related('customer', 'assigned_to').all().order_by('-created_at')
    else:
        customer = get_object_or_404(Customer, user=request.user)
        tickets = Ticket.objects.filter(customer=customer).order_by('-created_at')

    paginator = Paginator(tickets, 10)
    page = request.GET.get('page')
    tickets = paginator.get_page(page)

    return render(request, 'support/ticket_list.html', {'tickets': tickets})


@login_required
def ticket_create(request):
    """Create a new ticket. Customers create for themselves; staff can create for a customer via ?customer=<id>."""
    if request.method == 'POST':
        form = TicketForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            if request.user.role == User.ROLE_CUSTOMER:
                customer = get_object_or_404(Customer, user=request.user)
            else:
                cid = request.GET.get('customer')
                if cid:
                    customer = get_object_or_404(Customer, customer_id=cid)
                else:
                    messages.error(request, 'Spécifiez un client pour créer un ticket.')
                    return redirect('ticket_list')

            ticket.customer = customer
            ticket.save()

            # notify first admin (simple)
            admin_user = User.objects.filter(role=User.ROLE_ADMIN).first()
            if admin_user:
                Notification.objects.create(
                    user=admin_user,
                    notification_type='system',
                    title='Nouveau ticket',
                    message=f'Ticket {ticket.ticket_id} ouvert pour {customer.customer_id}',
                    priority='medium'
                )

            messages.success(request, 'Ticket créé avec succès.')
            return redirect('ticket_detail', ticket_id=ticket.ticket_id)
    else:
        form = TicketForm()

    return render(request, 'support/ticket_form.html', {'form': form})


@login_required
def ticket_detail(request, ticket_id):
    ticket = get_object_or_404(Ticket, ticket_id=ticket_id)

    # permission: staff or ticket owner
    if not (request.user.role in [User.ROLE_ADMIN, User.ROLE_EMPLOYEE] or ticket.customer.user == request.user):
        return HttpResponse(status=403)

    replies = ticket.replies.select_related('author').all()

    if request.method == 'POST':
        form = TicketReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.ticket = ticket
            reply.author = request.user
            reply.save()

            # notify ticket owner or assigned
            target_user = ticket.assigned_to if ticket.assigned_to else ticket.customer.user
            if target_user and target_user != request.user:
                Notification.objects.create(
                    user=target_user,
                    notification_type='system',
                    title='Réponse au ticket',
                    message=f'Nouvelle réponse sur {ticket.ticket_id}',
                    priority='medium'
                )

            messages.success(request, 'Réponse envoyée.')
            return redirect('ticket_detail', ticket_id=ticket.ticket_id)
    else:
        form = TicketReplyForm()

    return render(request, 'support/ticket_detail.html', {
        'ticket': ticket,
        'replies': replies,
        'form': form
    })


# ==================== Account Management Views ====================

@login_required
@user_passes_test(lambda u: u.role in [User.ROLE_ADMIN, User.ROLE_EMPLOYEE])
def account_list(request):
    """
    List all bank accounts.
    """
    accounts = Account.objects.select_related('customer', 'customer__user').all()
    
    # Search
    search = request.GET.get('search')
    if search:
        accounts = accounts.filter(
            models.Q(account_number__icontains=search) |
            models.Q(customer__customer_id__icontains=search) |
            models.Q(customer__user__first_name__icontains=search) |
            models.Q(customer__user__last_name__icontains=search)
        )
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        accounts = accounts.filter(status=status)
    
    # Pagination
    paginator = Paginator(accounts, 10)
    page = request.GET.get('page')
    accounts = paginator.get_page(page)
    
    return render(request, 'accounts/account_list.html', {'accounts': accounts})


@login_required
@user_passes_test(lambda u: u.role in [User.ROLE_ADMIN, User.ROLE_EMPLOYEE])
def account_create(request):
    """
    Create a new bank account for a customer.
    """
    if request.method == 'POST':
        form = AccountForm(request.POST)
        if form.is_valid():
            account = form.save()
            messages.success(request, f'Compte {account.account_number} créé avec succès.')
            
            # Create notification for customer
            Notification.objects.create(
                user=account.customer.user,
                notification_type='account',
                title='Nouveau Compte Créé',
                message=f'Votre compte {account.account_number} a été créé avec succès.',
                priority='medium'
            )
            
            return redirect('account_list')
    else:
        form = AccountForm()
    
    return render(request, 'accounts/account_form.html', {'form': form, 'action': 'Créer'})


@login_required
@user_passes_test(lambda u: u.role in [User.ROLE_ADMIN, User.ROLE_EMPLOYEE])
def account_detail(request, account_number):
    """
    View account details and transaction history.
    """
    account = get_object_or_404(
        Account.objects.select_related('customer', 'customer__user'),
        account_number=account_number
    )
    transactions = Transaction.objects.filter(
        account=account
    ).order_by('-created_at')[:50]
    
    return render(request, 'accounts/account_detail.html', {
        'account': account,
        'transactions': transactions
    })


@login_required
@user_passes_test(lambda u: u.role in [User.ROLE_ADMIN, User.ROLE_EMPLOYEE])
def account_update_status(request, account_number):
    """
    Update account status (active, inactive, frozen, closed).
    """
    account = get_object_or_404(Account, account_number=account_number)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        account.status = new_status
        account.save()
        
        messages.success(request, f'Statut du compte {account_number} mis à jour.')
        return redirect('account_detail', account_number=account_number)
    
    return render(request, 'accounts/account_status_form.html', {'account': account})


@login_required
@user_passes_test(lambda u: u.role == User.ROLE_ADMIN)
def account_delete(request, account_number):
    """
    Delete an account (admin only).
    """
    account = get_object_or_404(Account, account_number=account_number)
    
    if request.method == 'POST':
        customer = account.customer
        account_number_display = account.account_number
        account.delete()
        
        messages.success(request, f'Compte {account_number_display} supprimé avec succès.')
        
        # Check if customer has other accounts
        remaining_accounts = Account.objects.filter(customer=customer).count()
        if remaining_accounts == 0:
            # Optionally delete the customer too or keep them
            messages.info(request, f'Le client {customer.customer_id} n\'a plus de comptes.')
        
        return redirect('account_list')
    
    return render(request, 'accounts/account_confirm_delete.html', {'account': account})


# ==================== Transaction Views ====================

@login_required
@user_passes_test(lambda u: u.role in [User.ROLE_ADMIN, User.ROLE_EMPLOYEE])
def transaction_list(request):
    """
    List all transactions with filters.
    """
    transactions = Transaction.objects.select_related(
        'account', 'account__customer', 'account__customer__user'
    ).all()
    
    # Filters
    transaction_type = request.GET.get('type')
    if transaction_type:
        transactions = transactions.filter(transaction_type=transaction_type)
    
    date_from = request.GET.get('date_from')
    if date_from:
        transactions = transactions.filter(created_at__date__gte=date_from)
    
    date_to = request.GET.get('date_to')
    if date_to:
        transactions = transactions.filter(created_at__date__lte=date_to)
    
    # Pagination
    paginator = Paginator(transactions, 20)
    page = request.GET.get('page')
    transactions = paginator.get_page(page)
    
    return render(request, 'transactions/transaction_list.html', {
        'transactions': transactions,
        'filters': {
            'type': transaction_type,
            'date_from': date_from,
            'date_to': date_to,
        }
    })


@login_required
@user_passes_test(lambda u: u.role in [User.ROLE_ADMIN, User.ROLE_EMPLOYEE])
def deposit_view(request, account_number):
    """
    Handle deposit to an account.
    """
    account = get_object_or_404(Account, account_number=account_number)
    
    if request.method == 'POST':
        form = DepositWithdrawalForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            description = form.cleaned_data.get('description', '')
            
            new_balance = account.deposit(amount, description)
            
            messages.success(request, f'Dépôt de {amount}€ effectué. Nouveau solde: {new_balance}€')
            
            # Generate PDF receipt
            return redirect('account_detail', account_number=account_number)
    else:
        form = DepositWithdrawalForm()
    
    return render(request, 'transactions/deposit_form.html', {
        'form': form,
        'account': account
    })


@login_required
@user_passes_test(lambda u: u.role in [User.ROLE_ADMIN, User.ROLE_EMPLOYEE])
def withdrawal_view(request, account_number):
    """
    Handle withdrawal from an account.
    """
    account = get_object_or_404(Account, account_number=account_number)
    
    if request.method == 'POST':
        form = DepositWithdrawalForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            description = form.cleaned_data.get('description', '')
            
            try:
                new_balance = account.withdraw(amount, description)
                messages.success(request, f'Retrait de {amount}€ effectué. Nouveau solde: {new_balance}€')
                return redirect('account_detail', account_number=account_number)
            except ValueError as e:
                messages.error(request, str(e))
    else:
        form = DepositWithdrawalForm()
    
    return render(request, 'transactions/withdrawal_form.html', {
        'form': form,
        'account': account
    })


@login_required
@user_passes_test(lambda u: u.role in [User.ROLE_ADMIN, User.ROLE_EMPLOYEE])
def transfer_view(request):
    """
    Handle transfer between accounts.
    """
    if request.method == 'POST':
        form = TransferForm(request.POST)
        if form.is_valid():
            source_account = form.cleaned_data['source_account']
            target_account_number = form.cleaned_data['target_account_number']
            amount = form.cleaned_data['amount']
            description = form.cleaned_data.get('description', '')
            
            try:
                target_account = Account.objects.get(account_number=target_account_number)
                new_balance = source_account.transfer(amount, target_account, description)
                messages.success(
                    request,
                    f'Virement de {amount}€ de {source_account.account_number} vers '
                    f'{target_account_number} effectué. Nouveau solde: {new_balance}€'
                )
                return redirect('transfer_view')
            except Account.DoesNotExist:
                messages.error(request, 'Compte destinataire non trouvé.')
            except ValueError as e:
                messages.error(request, str(e))
    else:
        form = TransferForm()
    
    return render(request, 'transactions/transfer_form.html', {'form': form})


@login_required
@user_passes_test(lambda u: u.role == User.ROLE_CUSTOMER)
def customer_transfer_view(request):
    """
    Customer transfer between their own accounts.
    """
    customer = get_object_or_404(Customer, user=request.user)
    accounts = Account.objects.filter(customer=customer, status='active')
    
    if request.method == 'POST':
        form = TransferForm(request.POST, accounts=accounts)
        if form.is_valid():
            source_account = form.cleaned_data['source_account']
            target_account_number = form.cleaned_data['target_account_number']
            amount = form.cleaned_data['amount']
            description = form.cleaned_data.get('description', '')
            
            try:
                target_account = Account.objects.get(
                    account_number=target_account_number,
                    customer=customer
                )
                new_balance = source_account.transfer(amount, target_account, description)
                messages.success(
                    request,
                    f'Virement effectué avec succès. Nouveau solde: {new_balance}€'
                )
                return redirect('customer_dashboard')
            except Account.DoesNotExist:
                messages.error(request, 'Compte destinataire non trouvé ou ne vous appartient pas.')
            except ValueError as e:
                messages.error(request, str(e))
    else:
        form = TransferForm(accounts=accounts)
    
    return render(request, 'transactions/customer_transfer_form.html', {
        'form': form,
        'accounts': accounts
    })


# ==================== Employee Management Views ====================

@login_required
@user_passes_test(lambda u: u.role == User.ROLE_ADMIN)
def employee_list(request):
    """
    List all employees.
    """
    employees = Employee.objects.select_related('user').all()
    
    # Search
    search = request.GET.get('search')
    if search:
        employees = employees.filter(
            models.Q(employee_id__icontains=search) |
            models.Q(user__first_name__icontains=search) |
            models.Q(user__last_name__icontains=search) |
            models.Q(department__icontains=search)
        )
    
    return render(request, 'employees/employee_list.html', {'employees': employees})


@login_required
@user_passes_test(lambda u: u.role == User.ROLE_ADMIN)
def employee_create(request):
    """
    Create a new employee.
    """
    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name'],
                phone=form.cleaned_data.get('phone', ''),
                role=User.ROLE_EMPLOYEE
            )
            
            employee = form.save(commit=False)
            employee.user = user
            employee.save()
            
            messages.success(request, f'Employé {employee.employee_id} créé avec succès.')
            return redirect('employee_list')
    else:
        form = EmployeeForm()
    
    return render(request, 'employees/employee_form.html', {'form': form, 'action': 'Créer'})


@login_required
@user_passes_test(lambda u: u.role == User.ROLE_ADMIN)
def employee_detail(request, employee_id):
    """
    View employee details.
    """
    employee = get_object_or_404(
        Employee.objects.select_related('user'),
        employee_id=employee_id
    )
    
    return render(request, 'employees/employee_detail.html', {'employee': employee})


@login_required
@user_passes_test(lambda u: u.role == User.ROLE_ADMIN)
def employee_delete(request, employee_id):
    """
    Delete an employee (admin only).
    """
    employee = get_object_or_404(
        Employee.objects.select_related('user'),
        employee_id=employee_id
    )
    
    if request.method == 'POST':
        employee_id_display = employee.employee_id
        employee_name = employee.user.get_full_name()
        user = employee.user
        
        # Delete the employee record (this will cascade delete the User due to on_delete=CASCADE)
        employee.delete()
        
        messages.success(request, f'Employé {employee_id_display} ({employee_name}) supprimé avec succès.')
        return redirect('employee_list')
    
    return render(request, 'employees/employee_confirm_delete.html', {'employee': employee})


# ==================== Loan Management Views ====================

@login_required
@user_passes_test(lambda u: u.role in [User.ROLE_ADMIN, User.ROLE_EMPLOYEE])
def loan_list(request):
    """
    List all loans.
    """
    loans = Loan.objects.select_related('customer', 'customer__user').all()
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        loans = loans.filter(status=status)
    
    return render(request, 'loans/loan_list.html', {'loans': loans})


@login_required
@user_passes_test(lambda u: u.role == User.ROLE_ADMIN)
def loan_approval(request, loan_id):
    """
    Display loan approval/rejection form.
    """
    loan = get_object_or_404(
        Loan.objects.select_related('customer', 'customer__user'),
        loan_id=loan_id
    )
    
    # Only pending loans can be approved/rejected
    if loan.status != 'pending':
        messages.warning(request, 'Ce prêt a déjà été traité.')
        return redirect('loan_list')
    
    if request.method == 'POST':
        form = LoanApprovalForm(request.POST)
        if form.is_valid():
            action = form.cleaned_data['action']
            reason = form.cleaned_data['reason']
            
            if action == 'approve':
                loan.status = 'approved'
                loan.approved_by = request.user
                loan.approved_at = timezone.now()
                messages.success(request, f'Prêt {loan.loan_id} approuvé avec succès.')
                
                # Create notification for customer
                Notification.objects.create(
                    user=loan.customer.user,
                    notification_type='system',
                    title='Prêt Approuvé',
                    message=f'Votre demande de prêt de {loan.principal_amount}€ a été approuvée.',
                    priority='high'
                )
            else:
                loan.status = 'rejected'
                loan.rejection_reason = reason
                messages.success(request, f'Prêt {loan.loan_id} rejeté.')
                
                # Create notification for customer
                Notification.objects.create(
                    user=loan.customer.user,
                    notification_type='system',
                    title='Prêt Rejeté',
                    message=f'Votre demande de prêt de {loan.principal_amount}€ a été rejetée. Motif: {reason}',
                    priority='high'
                )
            
            loan.save()
            return redirect('loan_list')
    else:
        form = LoanApprovalForm()
    
    context = {
        'loan': loan,
        'form': form,
    }
    
    return render(request, 'loans/loan_approval.html', context)


@login_required
@user_passes_test(lambda u: u.role in [User.ROLE_ADMIN, User.ROLE_EMPLOYEE])
def loan_create(request):
    """
    Create a new loan for a customer.
    """
    if request.method == 'POST':
        form = LoanForm(request.POST)
        if form.is_valid():
            loan = form.save()
            messages.success(request, f'Prêt {loan.loan_id} créé avec succès.')
            return redirect('loan_list')
    else:
        form = LoanForm()
    
    return render(request, 'loans/loan_form.html', {'form': form, 'action': 'Créer'})


@login_required
@user_passes_test(lambda u: u.role == User.ROLE_CUSTOMER)
def customer_loans(request):
    """
    View customer's loans.
    """
    customer = get_object_or_404(Customer, user=request.user)
    loans = Loan.objects.filter(customer=customer)
    
    return render(request, 'loans/customer_loans.html', {'loans': loans})


@login_required
@user_passes_test(lambda u: u.role == User.ROLE_CUSTOMER)
def customer_loan_request(request):
    """
    Customer loan request form.
    """
    customer = get_object_or_404(Customer, user=request.user)
    
    if request.method == 'POST':
        form = LoanForm(request.POST)
        if form.is_valid():
            loan = form.save(commit=False)
            loan.customer = customer
            loan.status = 'pending'  # Set to pending for admin approval
            loan.save()
            
            # Notify admins about new loan request
            admins = User.objects.filter(role=User.ROLE_ADMIN)
            for admin in admins:
                Notification.objects.create(
                    user=admin,
                    notification_type='system',
                    title='Nouvelle demande de prêt',
                    message=f'{customer.user.get_full_name()} a demandé un prêt de {loan.principal_amount}€',
                    priority='high'
                )
            
            messages.success(request, 'Votre demande de prêt a été soumise avec succès. Vous serez notifié de la décision.')
            return redirect('customer_loans')
    else:
        # Pre-fill with default values
        form = LoanForm(initial={
            'loan_type': 'personal',
            'interest_rate': 5.0,
            'tenure_months': 12
        })
    
    context = {
        'form': form,
        'customer': customer,
    }
    
    return render(request, 'loans/loan_request_form.html', context)


# ==================== Notification Views ====================

@login_required
def notification_list(request):
    """
    List user's notifications.
    """
    notifications = Notification.objects.filter(user=request.user)
    
    # Mark all as read if requested
    if request.GET.get('mark_all_read'):
        notifications.update(is_read=True, read_at=timezone.now())
    
    return render(request, 'notifications/notification_list.html', {
        'notifications': notifications
    })


@login_required
def mark_notification_read(request, notification_id):
    """
    Mark a notification as read (AJAX).
    """
    notification = get_object_or_404(
        Notification,
        pk=notification_id,
        user=request.user
    )
    
    if request.method == 'POST':
        notification.mark_as_read()
        return JsonResponse({'success': True})
    
    return JsonResponse({'success': False})


# ==================== PDF Generation Views ====================

@login_required
def generate_transaction_receipt(request, transaction_id):
    """
    Generate PDF receipt for a transaction.
    """
    transaction = get_object_or_404(
        Transaction.objects.select_related('account', 'account__customer', 'account__customer__user'),
        transaction_id=transaction_id
    )
    
    # Check if user has permission
    if request.user.role == User.ROLE_CUSTOMER:
        customer = get_object_or_404(Customer, user=request.user)
        if transaction.account.customer != customer:
            messages.error(request, 'Vous n\'avez pas accès à ce reçu.')
            return redirect('dashboard')
    
    # Create PDF
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=20,
        alignment=1  # Center
    )
    
    normal_style = ParagraphStyle(
        'Normal',
        parent=styles['Normal'],
        fontSize=11,
        spaceAfter=10
    )
    
    # Build PDF content
    elements = []
    
    # Bank header
    elements.append(Paragraph('GASH BANK', title_style))
    elements.append(Paragraph('Reçu de Transaction', title_style))
    elements.append(Spacer(1, 20))
    
    # Transaction details
    elements.append(Paragraph(f'<b>Date:</b> {transaction.created_at.strftime("%d/%m/%Y %H:%M")}', normal_style))
    elements.append(Paragraph(f'<b>Numéro de Transaction:</b> {transaction.transaction_id}', normal_style))
    elements.append(Spacer(1, 20))
    
    # Account info
    elements.append(Paragraph(f'<b>Numéro de Compte:</b> {transaction.account.account_number}', normal_style))
    elements.append(Paragraph(f'<b>Titulaire:</b> {transaction.account.customer.user.get_full_name()}', normal_style))
    elements.append(Spacer(1, 20))
    
    # Transaction info
    elements.append(Paragraph(f'<b>Type:</b> {transaction.get_transaction_type_display()}', normal_style))
    elements.append(Paragraph(f'<b>Montant:</b> {transaction.amount} €', normal_style))
    elements.append(Paragraph(f'<b>Solde Après:</b> {transaction.balance_after} €', normal_style))
    
    if transaction.description:
        elements.append(Paragraph(f'<b>Description:</b> {transaction.description}', normal_style))
    
    elements.append(Spacer(1, 30))
    
    # Footer
    elements.append(Paragraph('Merci de votre confiance!', normal_style))
    elements.append(Paragraph('GASH BANK - Votre Banque de Confiance', normal_style))
    
    # Build PDF
    doc.build(elements)
    
    buffer.seek(0)
    response = FileResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="recu_{transaction.transaction_id}.pdf"'
    
    return response


@login_required
@user_passes_test(lambda u: u.role in [User.ROLE_ADMIN, User.ROLE_EMPLOYEE])
def generate_account_statement(request, account_number):
    """
    Generate PDF statement for an account.
    """
    account = get_object_or_404(
        Account.objects.select_related('customer', 'customer__user'),
        account_number=account_number
    )
    
    # Get transactions for statement
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    transactions = Transaction.objects.filter(account=account)
    
    if date_from:
        transactions = transactions.filter(created_at__date__gte=date_from)
    if date_to:
        transactions = transactions.filter(created_at__date__lte=date_to)
    
    transactions = transactions.order_by('-created_at')[:100]
    
    # Create PDF
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    
    elements = []
    
    # Title
    elements.append(Paragraph('Relevé de Compte', styles['Heading1']))
    elements.append(Spacer(1, 20))
    
    # Account info
    elements.append(Paragraph(f'<b>Numéro de Compte:</b> {account.account_number}', styles['Normal']))
    elements.append(Paragraph(f'<b>Titulaire:</b> {account.customer.user.get_full_name()}', styles['Normal']))
    elements.append(Paragraph(f'<b>Solde Actuel:</b> {account.balance} €', styles['Normal']))
    elements.append(Paragraph(f'<b>Date d\'émission:</b> {timezone.now().strftime("%d/%m/%Y")}', styles['Normal']))
    elements.append(Spacer(1, 20))
    
    # Transactions table
    if date_from or date_to:
        period_text = f"Période: {date_from or '...'} à {date_to or '...'}"
        elements.append(Paragraph(period_text, styles['Normal']))
        elements.append(Spacer(1, 10))
    
    # Table data
    table_data = [['Date', 'Type', 'Description', 'Montant', 'Solde']]
    for txn in transactions:
        amount_sign = f"+{txn.amount}" if txn.transaction_type == 'deposit' else f"-{txn.amount}"
        table_data.append([
            txn.created_at.strftime("%d/%m/%Y"),
            txn.get_transaction_type_display(),
            txn.description[:30] if txn.description else '-',
            amount_sign,
            txn.balance_after
        ])
    
    # Create table
    table = Table(table_data, colWidths=[1.2*inch, 1*inch, 2*inch, 1*inch, 1*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('ALIGN', (2, 1), (2, -1), 'LEFT'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.beige]),
    ]))
    
    elements.append(table)
    elements.append(Spacer(1, 30))
    elements.append(Paragraph('GASH BANK', styles['Normal']))
    
    doc.build(elements)
    
    buffer.seek(0)
    response = FileResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="releve_{account_number}.pdf"'
    
    return response


# ==================== Error Pages ====================

def handler404(request, exception):
    """Custom 404 error page."""
    return render(request, 'errors/404.html', status=404)


def handler500(request):
    """Custom 500 error page."""
    return render(request, 'errors/500.html', status=500)


# ==================== Profile & Settings Views ====================

@login_required
def profile_view(request):
    """
    Display user profile information.
    """
    user = request.user
    
    # Get customer or employee info if exists
    customer = None
    employee = None
    
    if user.role == User.ROLE_CUSTOMER:
        try:
            customer = Customer.objects.get(user=user)
        except Customer.DoesNotExist:
            pass
    elif user.role == User.ROLE_EMPLOYEE:
        try:
            employee = Employee.objects.get(user=user)
        except Employee.DoesNotExist:
            pass
    
    context = {
        'user': user,
        'customer': customer,
        'employee': employee,
    }
    
    return render(request, 'profile/profile.html', context)


@login_required
def settings_view(request):
    """
    User settings page for modifying profile and preferences.
    """
    user = request.user
    
    if request.method == 'POST':
        # Update user profile
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.phone = request.POST.get('phone', user.phone)
        user.address = request.POST.get('address', user.address)
        
        date_of_birth = request.POST.get('date_of_birth')
        if date_of_birth:
            from datetime import datetime
            try:
                user.date_of_birth = datetime.strptime(date_of_birth, '%Y-%m-%d').date()
            except ValueError:
                pass
        
        user.save()
        messages.success(request, 'Vos paramètres ont été mis à jour avec succès.')
        
        # Redirect to profile to show updated info
        return redirect('profile')
    
    context = {
        'user': user,
    }
    
    return render(request, 'profile/settings.html', context)


@login_required
def password_change_view(request):
    """
    Change user password.
    """
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password1 = request.POST.get('new_password1')
        new_password2 = request.POST.get('new_password2')
        
        if not request.user.check_password(old_password):
            messages.error(request, 'Le mot de passe actuel est incorrect.')
        elif new_password1 != new_password2:
            messages.error(request, 'Les nouveaux mots de passe ne correspondent pas.')
        elif len(new_password1) < 8:
            messages.error(request, 'Le nouveau mot de passe doit contenir au moins 8 caractères.')
        else:
            request.user.set_password(new_password1)
            request.user.save()
            messages.success(request, 'Votre mot de passe a été modifié avec succès. Veuillez vous reconnecter.')
            return redirect('login')
    
    return render(request, 'profile/settings.html', {'show_password': True})


# Import models at the end to avoid circular imports
from django.db import models


# ==================== Visual Dashboard (static) ====================
@login_required
@user_passes_test(lambda u: u.is_staff)
def visual_dashboard(request):
    """Render a dynamic visual dashboard (staff-only).

    Shows migration status and basic model counts.
    """
    # Migration status
    loader = MigrationLoader(connections['default'])
    total_migrations = len(loader.disk_migrations)
    applied_migrations = len(loader.applied_migrations)
    pending_migrations = total_migrations - applied_migrations

    # Model counts (safe imports)
    try:
        user_count = User.objects.count()
    except Exception:
        user_count = '–'
    try:
        customer_count = Customer.objects.count()
    except Exception:
        customer_count = '–'
    try:
        account_count = Account.objects.count()
    except Exception:
        account_count = '–'
    try:
        transaction_count = Transaction.objects.count()
    except Exception:
        transaction_count = '–'

    css_url = static('docs_style/style.css')

    context = {
        'total_migrations': total_migrations,
        'applied_migrations': applied_migrations,
        'pending_migrations': pending_migrations,
        'user_count': user_count,
        'customer_count': customer_count,
        'account_count': account_count,
        'transaction_count': transaction_count,
        'css_url': css_url,
    }

    return render(request, 'admin/visual_dashboard.html', context)


def visual_dashboard_public(request):
    """Public version of the visual dashboard for local dev (no auth).

    Intended only for local development/testing.
    """
    loader = MigrationLoader(connections['default'])
    total_migrations = len(loader.disk_migrations)
    applied_migrations = len(loader.applied_migrations)
    pending_migrations = total_migrations - applied_migrations

    try:
        user_count = User.objects.count()
    except Exception:
        user_count = '–'
    try:
        customer_count = Customer.objects.count()
    except Exception:
        customer_count = '–'
    try:
        account_count = Account.objects.count()
    except Exception:
        account_count = '–'
    try:
        transaction_count = Transaction.objects.count()
    except Exception:
        transaction_count = '–'

    context = {
        'total_migrations': total_migrations,
        'applied_migrations': applied_migrations,
        'pending_migrations': pending_migrations,
        'user_count': user_count,
        'customer_count': customer_count,
        'account_count': account_count,
        'transaction_count': transaction_count,
        'css_url': static('docs_style/style.css'),
    }
    return render(request, 'admin/visual_dashboard.html', context)

