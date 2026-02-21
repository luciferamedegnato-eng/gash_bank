"""
URL patterns for Bank Management System app
All application URLs mapped to views
"""

from django.urls import path
from django.contrib.auth import views as auth_views

from . import views

urlpatterns = [
    # ==================== Home Page ====================
    path('', views.home_view, name='home'),
     # Root -> login (simple landing)
     path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    
    # Password reset (optional)
    path('password-reset/', 
         auth_views.PasswordResetView.as_view(
             template_name='registration/password_reset.html',
             email_template_name='registration/password_reset_email.html',
             subject_template_name='registration/password_reset_subject.txt'
         ), 
         name='password_reset'),
    path('password-reset/done/',
         auth_views.PasswordResetDoneView.as_view(
             template_name='registration/password_reset_done.html'
         ),
         name='password_reset_done'),
    path('password-reset/confirm/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(
             template_name='registration/password_reset_confirm.html'
         ),
         name='password_reset_confirm'),
    path('password-reset/complete/',
         auth_views.PasswordResetCompleteView.as_view(
             template_name='registration/password_reset_complete.html'
         ),
         name='password_reset_complete'),
    
    # ==================== Dashboard URLs ====================
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('employee/dashboard/', views.employee_dashboard, name='employee_dashboard'),
    path('customer/dashboard/', views.customer_dashboard, name='customer_dashboard'),
    
    # ==================== Profile & Settings URLs ====================
    path('profile/', views.profile_view, name='profile'),
    path('settings/', views.settings_view, name='settings'),
    path('settings/password/', views.password_change_view, name='password_change'),
    
    # ==================== Customer URLs ====================
    path('customers/', views.customer_list, name='customer_list'),
    path('customers/create/', views.customer_create, name='customer_create'),
    path('customers/<str:customer_id>/', views.customer_detail, name='customer_detail'),
    path('customers/<str:customer_id>/edit/', views.customer_update, name='customer_update'),
    path('customers/<str:customer_id>/delete/', views.customer_delete, name='customer_delete'),
    
    # ==================== Archive URLs ====================
    path('archives/', views.archive_list, name='archive_list'),
    path('archives/<str:archive_id>/', views.archive_detail, name='archive_detail'),
    
     # ==================== Support (Tickets) URLs ====================
     path('support/tickets/', views.ticket_list, name='ticket_list'),
     path('support/tickets/create/', views.ticket_create, name='ticket_create'),
     path('support/tickets/<str:ticket_id>/', views.ticket_detail, name='ticket_detail'),
    
    # ==================== Account URLs ====================
    path('accounts/', views.account_list, name='account_list'),
    path('accounts/create/', views.account_create, name='account_create'),
    path('accounts/<str:account_number>/', views.account_detail, name='account_detail'),
    path('accounts/<str:account_number>/status/', views.account_update_status, name='account_status'),
    path('accounts/<str:account_number>/delete/', views.account_delete, name='account_delete'),
    path('accounts/<str:account_number>/deposit/', views.deposit_view, name='deposit'),
    path('accounts/<str:account_number>/withdrawal/', views.withdrawal_view, name='withdrawal'),
    
    # ==================== Transaction URLs ====================
    path('transactions/', views.transaction_list, name='transaction_list'),
    path('transfer/', views.transfer_view, name='transfer'),
     # alias for templates expecting 'transfer_view'
     path('transfer/', views.transfer_view, name='transfer_view'),
    path('customer/transfer/', views.customer_transfer_view, name='customer_transfer'),
    
    # ==================== Employee URLs ====================
    path('employees/', views.employee_list, name='employee_list'),
    path('employees/create/', views.employee_create, name='employee_create'),
    path('employees/<str:employee_id>/', views.employee_detail, name='employee_detail'),
    path('employees/<str:employee_id>/delete/', views.employee_delete, name='employee_delete'),
    
    # ==================== Loan URLs ====================
    path('loans/', views.loan_list, name='loan_list'),
    path('loans/create/', views.loan_create, name='loan_create'),
    path('loans/<str:loan_id>/approval/', views.loan_approval, name='loan_approval'),
    path('customer/loans/', views.customer_loans, name='customer_loans'),
    path('customer/loans/request/', views.customer_loan_request, name='customer_loan_request'),
    
    # ==================== Notification URLs ====================
    path('notifications/', views.notification_list, name='notification_list'),
    path('notifications/<int:notification_id>/mark-read/', 
         views.mark_notification_read, 
         name='mark_notification_read'),
    
    # ==================== PDF Generation URLs ====================
    path('transactions/<str:transaction_id>/receipt/', 
         views.generate_transaction_receipt, 
         name='transaction_receipt'),
    path('accounts/<str:account_number>/statement/', 
         views.generate_account_statement, 
         name='account_statement'),
]

