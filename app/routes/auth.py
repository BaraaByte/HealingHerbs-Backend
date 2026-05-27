from flask import Blueprint, request
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from app import db
from app.models.user import User, TokenBlacklist
from app.utils.response import APIResponse
from app.utils.errors import ValidationError, ConflictError, AuthenticationError, NotFoundError
from app.utils.decorators import token_required, optional_token
from datetime import datetime, timedelta

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user."""
    try:
        data = request.get_json()
        
        if not data:
            raise ValidationError("Request body is required")
        
        # Validate required fields
        required_fields = ['username', 'email', 'password']
        for field in required_fields:
            if not data.get(field):
                raise ValidationError(f"{field} is required")
        
        # Check if user exists
        if User.query.filter_by(username=data['username']).first():
            raise ConflictError("Username already exists")
        
        if User.query.filter_by(email=data['email']).first():
            raise ConflictError("Email already exists")
        
        # Create user
        user = User(
            username=data['username'],
            email=data['email'],
            first_name=data.get('first_name', ''),
            last_name=data.get('last_name', ''),
            age=data.get('age'),
            height=data.get('height'),
            weight=data.get('weight'),
            gender=data.get('gender'),
            diseases=data.get('diseases'),
            allergies=data.get('allergies'),
            medications=data.get('medications'),
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        # Generate tokens
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)
        
        return APIResponse.success({
            'user': user.to_dict(include_email=True),
            'access_token': access_token,
            'refresh_token': refresh_token,
        }, message="User registered successfully", status_code=201)
    
    except (ValidationError, ConflictError) as e:
        return APIResponse.error(str(e), status_code=e.status_code)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@auth_bp.route('/login', methods=['POST'])
def login():
    """Login user."""
    try:
        data = request.get_json()
        
        if not data:
            raise ValidationError("Request body is required")
        
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            raise ValidationError("Email and password are required")
        
        user = User.query.filter_by(email=email).first()
        
        if not user or not user.check_password(password):
            raise AuthenticationError("Invalid email or password")
        
        if not user.is_active:
            raise AuthenticationError("User account is inactive")
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # Generate tokens
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)
        
        return APIResponse.success({
            'user': user.to_dict(include_email=True),
            'access_token': access_token,
            'refresh_token': refresh_token,
        }, message="Login successful")
    
    except (ValidationError, AuthenticationError) as e:
        return APIResponse.error(str(e), status_code=e.status_code)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token."""
    try:
        identity = get_jwt_identity()
        user = User.query.get(identity)
        
        if not user or not user.is_active:
            raise AuthenticationError("User not found or inactive")
        
        access_token = create_access_token(identity=user.id)
        
        return APIResponse.success({
            'access_token': access_token,
        }, message="Token refreshed")
    
    except AuthenticationError as e:
        return APIResponse.error(str(e), status_code=401)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@auth_bp.route('/logout', methods=['POST'])
@token_required
def logout(current_user):
    """Logout user (blacklist token)."""
    try:
        from flask_jwt_extended import get_jwt
        jti = get_jwt()['jti']
        
        blacklisted_token = TokenBlacklist(jti=jti)
        db.session.add(blacklisted_token)
        db.session.commit()
        
        return APIResponse.success(message="Logged out successfully")
    
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@auth_bp.route('/me', methods=['GET'])
@token_required
def get_current_user(current_user):
    """Get current user profile."""
    return APIResponse.success(current_user.to_dict(include_email=True))


@auth_bp.route('/me', methods=['PUT'])
@auth_bp.route('/update-profile', methods=['PUT'])
@token_required
def update_profile(current_user):
    """Update user profile."""
    try:
        data = request.get_json()
        
        if not data:
            raise ValidationError("Request body is required")
        
        # Update allowed fields
        allowed_fields = [
            'first_name', 'last_name', 'bio', 'age', 'height', 'weight', 'profile_picture',
            'gender', 'diseases', 'allergies', 'medications'
        ]
        for field in allowed_fields:
            if field in data:
                setattr(current_user, field, data[field])
        
        db.session.commit()
        
        return APIResponse.success(current_user.to_dict(include_email=True), message="Profile updated")
    
    except ValidationError as e:
        return APIResponse.error(str(e), status_code=400)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@auth_bp.route('/change-password', methods=['POST'])
@token_required
def change_password(current_user):
    """Change user password."""
    try:
        data = request.get_json()
        
        if not data:
            raise ValidationError("Request body is required")
        
        old_password = data.get('old_password')
        new_password = data.get('new_password')
        
        if not old_password or not new_password:
            raise ValidationError("Old password and new password are required")
        
        if not current_user.check_password(old_password):
            raise AuthenticationError("Old password is incorrect")
        
        if len(new_password) < 6:
            raise ValidationError("New password must be at least 6 characters")
        
        current_user.set_password(new_password)
        db.session.commit()
        
        return APIResponse.success(message="Password changed successfully")
    
    except (ValidationError, AuthenticationError) as e:
        return APIResponse.error(str(e), status_code=e.status_code)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)
