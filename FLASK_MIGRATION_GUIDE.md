# FLASK MIGRATION GUIDE

## Overview
This guide provides step-by-step instructions to migrate from Django to Flask while maintaining API compatibility with the React frontend.

---

## PHASE 1: FOUNDATION SETUP

### Step 1: Environment & Dependencies

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install core dependencies
pip install flask flask-cors flask-jwt-extended flask-sqlalchemy marshmallow python-dotenv requests
pip install email-validator authlib cryptography
```

### Step 2: Project Structure

```
flask_app/
├── app.py                    # Main Flask app
├── config.py                 # Configuration
├── .env                      # Secrets (gitignore)
├── requirements.txt          # Dependencies
├── migrations/               # Database migrations
├── models/
│   ├── __init__.py
│   ├── user.py
│   ├── appointment.py
│   ├── community.py
│   ├── herb.py
│   ├── chat.py
│   └── health.py
├── schemas/                  # Marshmallow schemas
│   ├── __init__.py
│   ├── user_schema.py
│   └── ...
├── routes/
│   ├── __init__.py
│   ├── auth.py
│   ├── appointments.py
│   ├── community.py
│   ├── herbs.py
│   ├── ai_chat.py
│   └── health.py
├── services/                 # Business logic
│   ├── __init__.py
│   ├── auth_service.py
│   ├── oauth_service.py
│   ├── ai_service.py
│   └── email_service.py
└── utils/
    ├── __init__.py
    ├── decorators.py
    ├── errors.py
    └── response_formatter.py
```

### Step 3: Configuration (.env)

```env
# Flask
FLASK_ENV=development
SECRET_KEY=your-secret-key-here

# Database
DATABASE_URL=sqlite:///app.db
# For MySQL: mysql+pymysql://user:password@localhost/db_name

# JWT
JWT_SECRET_KEY=your-jwt-secret
JWT_ACCESS_TOKEN_EXPIRES=900  # 15 minutes
JWT_REFRESH_TOKEN_EXPIRES=2592000  # 30 days

# Email
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=healingherbproject@gmail.com
MAIL_PASSWORD=your-app-password

# OAuth
GOOGLE_CLIENT_ID=YOUR_CLIENT_ID.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=YOUR_CLIENT_SECRE
GITHUB_CLIENT_ID=your-github-id
GITHUB_CLIENT_SECRET=your-github-secret

# OpenRouter AI
OPENROUTER_API_KEY=sk-or-v1-...

# CORS
CORS_ORIGINS=["http://localhost:3000", "https://healing-herb-frontend.com"]
```

---

## PHASE 2: DATABASE MODELS

### models/user.py

```python
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import uuid

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    django_user_id = db.Column(db.Integer, unique=True)  # For Django compatibility
    username = db.Column(db.String(150), unique=True, nullable=False)
    email = db.Column(db.String(254), unique=True, nullable=False)
    first_name = db.Column(db.String(150))
    last_name = db.Column(db.String(150))
    password_hash = db.Column(db.String(255))
    
    # Health profile
    age = db.Column(db.Integer)
    height = db.Column(db.Float)  # cm
    weight = db.Column(db.Float)  # kg
    gender = db.Column(db.String(10), choices=['male', 'female'])
    diseases = db.Column(db.Text)
    allergies = db.Column(db.Text)
    medications = db.Column(db.Text)
    
    actived_account = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    appointments = db.relationship('Appointment', backref='user', lazy='dynamic')
    recipes = db.relationship('Recipe', backref='author', lazy='dynamic')
    questions = db.relationship('Question', backref='author', lazy='dynamic')
    answers = db.relationship('Answer', backref='author', lazy='dynamic')
    medical_tests = db.relationship('MedicalTest', backref='user', lazy='dynamic')
    daily_stats = db.relationship('DailyStats', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'age': self.age,
            'height': self.height,
            'weight': self.weight,
            'gender': self.gender,
            'diseases': self.diseases,
            'allergies': self.allergies,
            'medications': self.medications
        }


class GoogleAuth(db.Model):
    __tablename__ = 'google_auth'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    user = db.relationship('User', backref='google_auth')
    sub = db.Column(db.String(255), unique=True)
    expires_in = db.Column(db.Integer, default=3599)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime)


class GitHubAuth(db.Model):
    __tablename__ = 'github_auth'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    user = db.relationship('User', backref='github_auth')
    username = db.Column(db.String(255))
    access_token = db.Column(db.Text)
    user_github_id = db.Column(db.BigInteger)
    avatar_url = db.Column(db.String(500))


class ResetPassword(db.Model):
    __tablename__ = 'reset_password'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    user = db.relationship('User', backref='reset_tokens')
    token = db.Column(db.Text, unique=True)
    expired_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class TokenBlacklist(db.Model):
    __tablename__ = 'token_blacklist'
    
    id = db.Column(db.Integer, primary_key=True)
    jti = db.Column(db.String(36), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
```

### models/appointment.py

```python
from datetime import datetime
import uuid

class Appointment(db.Model):
    __tablename__ = 'appointments'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    time = db.Column(db.Time, nullable=False)
    location = db.Column(db.Text)
    appointments_to = db.Column(db.Text)  # Doctor/Hospital name
    appointment_type = db.Column(db.String(20), default='regular')
    notes_or_details = db.Column(db.Text)
    reminded = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    TYPES = [
        'medical', 'regular', 'follow-up', 'emergency', 'annual',
        'consultation', 'diagnostic', 'procedure', 'second_opinion',
        'telemedicine', 'physical_exam', 'group_session', 'home_visit', 'virtual'
    ]
```

### models/community.py

```python
from datetime import datetime
import uuid

class Recipe(db.Model):
    __tablename__ = 'recipes'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    author_id = db.Column(db.String(36), db.ForeignKey('users.id'))
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    ingredients = db.Column(db.Text)  # One per line
    instructions = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Question(db.Model):
    __tablename__ = 'questions'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    author_id = db.Column(db.String(36), db.ForeignKey('users.id'))
    title = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    answers = db.relationship('Answer', backref='question', lazy='dynamic', cascade='all, delete-orphan')


class Answer(db.Model):
    __tablename__ = 'answers'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    question_id = db.Column(db.String(36), db.ForeignKey('questions.id'), nullable=False)
    author_id = db.Column(db.String(36), db.ForeignKey('users.id'))
    body = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
```

### models/herb.py

```python
from datetime import datetime
import uuid

class Herb(db.Model):
    __tablename__ = 'herbs'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    uses = db.Column(db.Text)
    benefits = db.Column(db.Text)
    harms = db.Column(db.Text)
    image_url = db.Column(db.String(500))
    stories = db.relationship('HerbStory', backref='herb', lazy='dynamic')


class HerbStory(db.Model):
    __tablename__ = 'herb_stories'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    herb_id = db.Column(db.String(36), db.ForeignKey('herbs.id'), nullable=False)
    title = db.Column(db.String(70), nullable=False)
    short_description = db.Column(db.String(120))
    story = db.Column(db.Text)
    image_url = db.Column(db.String(500))
```

### models/chat.py

```python
from datetime import datetime
import uuid

class AIChatTicket(db.Model):
    __tablename__ = 'ai_chat_tickets'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(50))
    code = db.Column(db.String(10), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    history = db.relationship('AIChatHistory', backref='ticket', lazy='dynamic')


class AIChatHistory(db.Model):
    __tablename__ = 'ai_chat_history'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    ticket_id = db.Column(db.String(36), db.ForeignKey('ai_chat_tickets.id'), nullable=False)
    user_message = db.Column(db.Text)
    ai_response = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
```

### models/health.py

```python
from datetime import datetime, date
import uuid

class MedicalTest(db.Model):
    __tablename__ = 'medical_tests'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    time = db.Column(db.Time)
    title = db.Column(db.String(255), nullable=False)
    subtitle = db.Column(db.String(255))
    result = db.Column(db.Text)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class DailyStats(db.Model):
    __tablename__ = 'daily_stats'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    date = db.Column(db.Date, default=date.today, nullable=False)
    sugar_level = db.Column(db.Float)  # mg/dL
    blood_pressure_systolic = db.Column(db.Integer)
    blood_pressure_diastolic = db.Column(db.Integer)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
```

---

## PHASE 3: AUTHENTICATION

### utils/response_formatter.py

```python
from flask import jsonify

def success_response(data=None, message="Success", status_code=200):
    """Format successful response"""
    response = {
        "status": True,
        "message": message
    }
    if data:
        response["data"] = data
    return jsonify(response), status_code


def error_response(error, message=None, status_code=400):
    """Format error response"""
    return jsonify({
        "status": False,
        "error": message or str(error)
    }), status_code
```

### services/auth_service.py

```python
from flask_jwt_extended import create_access_token, create_refresh_token
from models.user import User, db, ResetPassword
from datetime import datetime, timedelta
import secrets
import string

class AuthService:
    @staticmethod
    def register(username, email, password, first_name, last_name, **kwargs):
        # Check if user exists
        if User.query.filter_by(username=username).first():
            raise ValueError("Username already exists")
        if User.query.filter_by(email=email).first():
            raise ValueError("Email already exists")
        
        # Create user
        user = User(
            username=username,
            email=email,
            first_name=first_name,
            last_name=last_name,
            age=kwargs.get('age'),
            height=kwargs.get('height'),
            weight=kwargs.get('weight'),
            gender=kwargs.get('gender'),
            diseases=kwargs.get('diseases'),
            allergies=kwargs.get('allergies'),
            medications=kwargs.get('medications')
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # Generate tokens
        tokens = AuthService.generate_tokens(user)
        return {
            'status': True,
            'message': 'Registration successful',
            'tokens': tokens
        }
    
    @staticmethod
    def login(username, password):
        user = User.query.filter_by(username=username).first()
        if not user or not user.check_password(password):
            raise ValueError("Invalid credentials")
        
        tokens = AuthService.generate_tokens(user)
        return {
            'status': True,
            'message': 'Login successful',
            'tokens': tokens
        }
    
    @staticmethod
    def generate_tokens(user):
        access_token = create_access_token(identity=str(user.id), expires_delta=timedelta(minutes=15))
        refresh_token = create_refresh_token(identity=str(user.id), expires_delta=timedelta(days=30))
        return {
            'access': access_token,
            'refresh': refresh_token,
            'access_token': access_token,  # Frontend compatibility
            'refresh_token': refresh_token  # Frontend compatibility
        }
    
    @staticmethod
    def request_password_reset(email):
        user = User.query.filter_by(email=email).first()
        if not user:
            raise ValueError("User not found")
        
        # Generate reset token
        token = secrets.token_urlsafe(32)
        reset = ResetPassword(
            user_id=user.id,
            token=token,
            expired_at=datetime.utcnow() + timedelta(minutes=30)
        )
        db.session.add(reset)
        db.session.commit()
        
        # Send email (implement email service)
        return {'status': True, 'message': 'Reset email sent'}
```

### routes/auth.py

```python
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from services.auth_service import AuthService
from models.user import User
from utils.response_formatter import success_response, error_response
from utils.decorators import validate_request

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/register/', methods=['POST'])
def register():
    try:
        data = request.get_json()
        result = AuthService.register(
            username=data['username'],
            email=data['email'],
            password=data['password'],
            first_name=data.get('first_name'),
            last_name=data.get('last_name'),
            age=data.get('age'),
            height=data.get('height'),
            weight=data.get('weight'),
            gender=data.get('gender'),
            diseases=data.get('diseases'),
            allergies=data.get('allergies'),
            medications=data.get('medications')
        )
        return success_response(result, status_code=201)
    except ValueError as e:
        return error_response(str(e), status_code=400)
    except Exception as e:
        return error_response(str(e), status_code=500)

@auth_bp.route('/login/', methods=['POST'])
def login():
    try:
        data = request.get_json()
        result = AuthService.login(data['username'], data['password'])
        return success_response(result)
    except ValueError as e:
        return error_response(str(e), status_code=401)
    except Exception as e:
        return error_response(str(e), status_code=500)

@auth_bp.route('/account/userProfile/', methods=['GET', 'PUT'])
@jwt_required()
def user_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return error_response("User not found", status_code=404)
    
    if request.method == 'GET':
        return success_response({
            'user': user.to_dict()
        })
    
    elif request.method == 'PUT':
        data = request.get_json()
        # Update user fields
        if 'first_name' in data:
            user.first_name = data['first_name']
        if 'last_name' in data:
            user.last_name = data['last_name']
        if 'age' in data:
            user.age = int(data['age'])
        # ... update other fields
        db.session.commit()
        return success_response({'message': 'Profile updated successfully'})
```

---

## PHASE 4: MAIN APP INITIALIZATION

### config.py

```python
import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///app.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JWT Configuration
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=15)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    
    # CORS
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*')
    
    # Email
    MAIL_SERVER = os.getenv('MAIL_SERVER')
    MAIL_PORT = int(os.getenv('MAIL_PORT', 587))
    MAIL_USE_TLS = os.getenv('MAIL_USE_TLS', True)
    MAIL_USERNAME = os.getenv('MAIL_USERNAME')
    MAIL_PASSWORD = os.getenv('MAIL_PASSWORD')
```

### app.py

```python
from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_sqlalchemy import SQLAlchemy
from config import Config
from models.user import db
from routes import auth_bp, appointments_bp, community_bp, herbs_bp, ai_chat_bp, health_bp

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize extensions
    db.init_app(app)
    CORS(app)
    jwt = JWTManager(app)
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(appointments_bp)
    app.register_blueprint(community_bp)
    app.register_blueprint(herbs_bp)
    app.register_blueprint(ai_chat_bp)
    app.register_blueprint(health_bp)
    
    # Create tables
    with app.app_context():
        db.create_all()
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        return {'status': False, 'error': 'Not found'}, 404
    
    @app.errorhandler(500)
    def server_error(e):
        return {'status': False, 'error': 'Server error'}, 500
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
```

---

## REMAINING PHASES

### Phase 5: Endpoints (appointments, community, herbs, AI chat, health)
- Implement all routes following the same pattern
- Use Marshmallow for validation
- Implement all business logic services

### Phase 6: OAuth Integration
- Implement Google OAuth callback
- Implement GitHub OAuth callback
- Use authlib for OAuth flows

### Phase 7: AI Integration
- Integrate OpenRouter API
- Create AI service for chat
- Implement recipe moderation

### Phase 8: Testing & Deployment
- Write unit tests
- Integration tests
- Set up CI/CD
- Deploy to production

---

## QUICK REFERENCE: Django → Flask Mapping

| Django | Flask |
|--------|-------|
| `models.Model` | `db.Model` |
| `serializers` | `Marshmallow` schemas |
| `APIView` | `Blueprint` routes |
| `@api_view` | Route decorator |
| `permission_classes` | Custom decorators |
| `@require_http_methods` | Route decorator |
| `Response()` | `jsonify()` |
| `status.HTTP_*` | HTTP codes |
| `timezone.now()` | `datetime.utcnow()` |
| `@transaction.atomic` | Context manager |
| `queryset.all()` | `.query.all()` |
| `get_object_or_404` | `.query.get()` or 404 |
| `@login_required` | `@jwt_required()` |

---

## IMPORTANT: Frontend Compatibility

The frontend expects specific response format:

```javascript
// Frontend code
const { data: { data } } = await api.get('/api/v1/appointments');
```

This means responses should be:
```json
{
  "status": true,
  "data": {
    "appointments": [...]
  }
}
```

Or for errors:
```json
{
  "status": false,
  "error": "Error message"
}
```

**Always wrap responses with the `data` property!**

---

## DEPLOYMENT CHECKLIST

- [ ] Move secrets to environment variables
- [ ] Set DEBUG=False in production
- [ ] Use production database (PostgreSQL)
- [ ] Set up proper CORS origins
- [ ] Enable HTTPS
- [ ] Set up logging
- [ ] Configure token refresh strategy
- [ ] Set up monitoring/error tracking
- [ ] Load test the application
- [ ] Prepare database migration from Django
- [ ] Set up backup strategy
