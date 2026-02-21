"""
Custom authentication backend for email-based authentication.
This allows users to log in using their email address or customer ID instead of username.
"""

from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model

User = get_user_model()


class EmailBackend(ModelBackend):
    """
    Authentication backend that allows users to log in using their email address
    or customer ID. This extends the default ModelBackend to support email-based 
    and customer ID-based authentication.
    """
    
    def authenticate(self, request, username=None, password=None, **kwargs):
        """
        Authenticate a user using their email address or customer ID.
        
        This method handles three cases:
        1. When username is passed directly (from Django auth system)
        2. When email is passed as kwarg (from our login_view)
        3. When customer ID is passed (e.g., CUST202602180001)
        """
        # If username is provided, use it (Django standard)
        # If not, check for email in kwargs
        if username is None:
            # Check 'username', 'email', or 'customer_id' in kwargs
            username = kwargs.get('username') or kwargs.get('email') or kwargs.get('customer_id')
        
        if username is None or password is None:
            return None
        
        # Normalize username to lowercase for case-insensitive email lookup
        username = username.strip().lower()
        
        # Try to find user by email first
        user = None
        try:
            user = User.objects.get(email__iexact=username)
        except User.DoesNotExist:
            # If not found by email, try to find by customer ID
            from .models import Customer
            try:
                customer = Customer.objects.get(customer_id__iexact=username)
                user = customer.user
            except Customer.DoesNotExist:
                # Run default password hasher to prevent timing attacks
                User().set_password(password)
                return None
        
        if user is None:
            return None
        
        # Check if the password is correct
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None

