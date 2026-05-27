# README for Flask Backend

## Healing Herbs - Flask Backend

Modern, optimized Flask API for the Healing Herbs application.

### Features

- ✅ REST API with JWT authentication
- ✅ User authentication (register, login, JWT refresh)
- ✅ Appointment management
- ✅ Herbs database
- ✅ Community (recipes, questions, answers)
- ✅ AI-powered chatbot
- ✅ Health metrics tracking
- ✅ Medical tests tracking
- ✅ Role-based access control
- ✅ Rate limiting and CORS
- ✅ Comprehensive error handling

### Quick Start

1. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Setup environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Run application**
   ```bash
   python run.py
   # Or use: python -m flask run
   ```

### API Endpoints

All endpoints are prefixed with `/api/v1/`

#### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login user
- `POST /auth/refresh` - Refresh access token
- `POST /auth/logout` - Logout user
- `GET /auth/me` - Get current user profile
- `PUT /auth/update-profile` - Update profile
- `POST /auth/change-password` - Change password

#### Appointments
- `GET /appointments/` - List appointments
- `POST /appointments/` - Create appointment
- `GET /appointments/<id>` - Get appointment
- `PUT /appointments/<id>` - Update appointment
- `DELETE /appointments/<id>` - Delete appointment

#### Herbs
- `GET /herbs/` - List herbs
- `GET /herbs/<id>` - Get herb details
- `POST /herbs/` - Create herb (admin)
- `PUT /herbs/<id>` - Update herb (admin)
- `DELETE /herbs/<id>` - Delete herb (admin)

#### Community
- `GET /community/recipes` - List recipes
- `POST /community/recipes` - Create recipe
- `GET /community/recipes/<id>` - Get recipe
- `PUT /community/recipes/<id>` - Update recipe
- `DELETE /community/recipes/<id>` - Delete recipe
- `POST /community/recipes/<id>/like` - Like recipe

- `GET /community/questions` - List questions
- `POST /community/questions` - Create question
- `GET /community/questions/<id>` - Get question with answers
- `POST /community/questions/<id>/answers` - Create answer

#### AI Chat
- `GET /ai/chat` - Get chat history
- `POST /ai/chat` - Send message to AI
- `DELETE /ai/chat/<id>` - Delete message

#### Health
- `GET /health/metrics` - Get health metrics
- `POST /health/metrics` - Create health metric
- `DELETE /health/metrics/<id>` - Delete metric

- `GET /health/medical-tests` - Get medical tests
- `POST /health/medical-tests` - Create medical test
- `DELETE /health/medical-tests/<id>` - Delete test

### Database Models

- **User** - User account with profile
- **TokenBlacklist** - Blacklisted JWT tokens
- **Appointment** - Medical appointments
- **Herb** - Herbal remedies database
- **Recipe** - Community recipes
- **Question** - Community Q&A questions
- **Answer** - Answers to questions
- **Comment** - Comments on recipes/answers
- **Vote** - Voting system
- **ChatHistory** - AI chat history
- **HealthMetric** - User health metrics
- **MedicalTest** - User medical test records

### Configuration

Environment variables in `.env`:

```env
FLASK_ENV=development
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///app.db
JWT_SECRET_KEY=your-jwt-secret
MAIL_SERVER=smtp.gmail.com
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
OPENROUTER_API_KEY=your-api-key
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

### Security

- ✅ Password hashing with werkzeug
- ✅ JWT token authentication
- ✅ Token blacklist for logout
- ✅ Environment variables for secrets
- ✅ CORS properly configured
- ✅ Rate limiting
- ✅ SQL injection prevention (SQLAlchemy)
- ✅ CSRF protection ready

### Production Deployment

1. **Use PostgreSQL** instead of SQLite:
   ```env
   DATABASE_URL=postgresql://user:password@localhost/healing_herbs
   ```

2. **Use Gunicorn**:
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 "app:create_app()"
   ```

3. **Setup environment**:
   ```bash
   FLASK_ENV=production python run.py
   ```

4. **Use reverse proxy** (Nginx):
   - Serve static files
   - SSL/TLS termination
   - Load balancing

### Development

```bash
# Run with auto-reload
flask run --reload

# Run tests
pytest

# Create database
flask shell
>>> from app import db
>>> db.create_all()
```

### API Response Format

All responses follow this format:

**Success:**
```json
{
  "status": true,
  "message": "Success message",
  "data": { /* payload */ }
}
```

**Error:**
```json
{
  "status": false,
  "message": "Error message",
  "error_code": "ERROR_CODE"
}
```

**Paginated:**
```json
{
  "status": true,
  "data": [ /* items */ ],
  "pagination": {
    "total": 100,
    "page": 1,
    "per_page": 20,
    "pages": 5
  }
}
```

### Error Codes

- `VALIDATION_ERROR` - Request validation failed
- `AUTHENTICATION_ERROR` - Authentication failed
- `AUTHORIZATION_ERROR` - Not authorized for resource
- `NOT_FOUND` - Resource not found
- `CONFLICT` - Resource conflict (e.g., duplicate)
- `SERVER_ERROR` - Internal server error

### Contributing

1. Create feature branch
2. Write tests
3. Make changes
4. Run tests
5. Submit PR

### License

Proprietary - Healing Herbs Project
