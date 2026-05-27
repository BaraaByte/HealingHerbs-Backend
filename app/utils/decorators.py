from functools import wraps
from flask import request
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity, get_jwt
from app.models.user import User
from app.utils.errors import AuthenticationError, AuthorizationError
from app.utils.response import APIResponse


def token_required(fn):
    """Decorator to require JWT token."""
    @wraps(fn)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            current_user_id = get_jwt_identity()
            current_user = User.query.get(current_user_id)
            
            if not current_user:
                raise AuthenticationError("User not found")
            
            return fn(current_user, *args, **kwargs)
        except Exception as e:
            if isinstance(e, AuthenticationError):
                raise
            raise AuthenticationError(str(e))
    
    return decorated_function


def admin_required(fn):
    """Decorator to require admin role."""
    @wraps(fn)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            current_user_id = get_jwt_identity()
            current_user = User.query.get(current_user_id)
            
            if not current_user:
                raise AuthenticationError("User not found")
            
            if current_user.role.value != 'admin':
                raise AuthorizationError("Admin access required")
            
            return fn(current_user, *args, **kwargs)
        except Exception as e:
            if isinstance(e, (AuthenticationError, AuthorizationError)):
                raise
            raise AuthenticationError(str(e))
    
    return decorated_function


def optional_token(fn):
    """Decorator for optional JWT token (can be authenticated or anonymous)."""
    @wraps(fn)
    def decorated_function(*args, **kwargs):
        current_user = None
        try:
            verify_jwt_in_request(optional=True)
            current_user_id = get_jwt_identity()
            if current_user_id:
                current_user = User.query.get(current_user_id)
        except:
            pass
        
        return fn(current_user, *args, **kwargs)
    
    return decorated_function
