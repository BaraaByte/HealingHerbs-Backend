# Healing Herbs Application - Complete Codebase Analysis

## Project Overview
**Healing Herbs** is a comprehensive healthcare application combining herbal medicine, community engagement, and AI-powered health coaching. Built with Django backend and React frontend, targeting Egyptian users with Arabic/English support.

---

## BACKEND ARCHITECTURE

### Stack & Configuration
| Component | Details |
|-----------|---------|
| Framework | Django 4.2 + Django REST Framework |
| Database | SQLite (main.db) |
| Authentication | JWT SimpleJWT (15-min access, 30-day refresh) |
| CORS | Enabled for all origins |
| Email | Gmail SMTP (healingherbproject@gmail.com) |
| AI Integration | OpenRouter API (Meta Llama models) |
| Environment | DEBUG=True, ALLOWED_HOSTS=["*"] |

### Installed Python Dependencies
```
django
djangorestframework
djangorestframework-simplejwt
django-cors-headers
python-dotenv
arabic_reshaper
user_agents
whitenoise
reportlab
python-bidi
requests
pytz
```

---

## DJANGO APPS & ENDPOINTS (40+ total)

### 1. **AUTHENTICATION App** (`/auth/`)
**Purpose**: User management, OAuth, JWT tokens

#### Models:
- **Users**: Extended Django User profile
  - Fields: id (UUID), age, height, weight, gender, diseases, allergies, medications, actived_account, created_at
  - Related to Django's native User model (OneToOne)
  
- **GoogleAuth**: OAuth2 Google tokens
  - Fields: id, user (FK), sub, expires_in, created_at, expires_at
  
- **GitHubAuth**: OAuth2 GitHub tokens
  - Fields: id, user (FK), username, access_token, user_github_id, avatar_url
  
- **ResetPassword**: Password reset tokens
  - Fields: id, user (FK), token, expired_at

#### API Endpoints:

| Method | Endpoint | Purpose | Auth | Response |
|--------|----------|---------|------|----------|
| POST | `/auth/register/` | User registration | AllowAny | `{status, tokens}` |
| POST | `/auth/login/` | JWT login | AllowAny | `{status, tokens: {access, refresh}}` |
| POST | `/auth/token/refresh/` | Refresh JWT | AllowAny | `{access, refresh}` |
| POST | `/auth/token/verify/` | Verify JWT | AllowAny | `{valid}` |
| POST | `/auth/logout/` | Blacklist refresh token | IsAuthenticated | `{message}` |
| GET | `/auth/oauth/<provider>/` | OAuth redirect | AllowAny | `{google_url\|github_url}` |
| GET | `/auth/oauth/<provider>/callback/` | OAuth callback | AllowAny | `{tokens, redirect_to}` |
| POST | `/auth/account/resetPassword/` | Request reset | AllowAny | `{email sent}` |
| PATCH | `/auth/account/resetPasswordConfirm/` | Confirm reset | AllowAny | `{success}` |
| GET | `/auth/account/userProfile/` | Get user profile | IsAuthenticated | `{user data}` |
| PUT | `/auth/account/userProfile/` | Update profile | IsAuthenticated | `{updated profile}` |

**Key Features**:
- OAuth2 with Google & GitHub
- Token blacklisting on logout
- Auto-logout middleware for expired tokens
- Email verification for password reset
- Extended user profile beyond Django User

---

### 2. **APPOINTMENTS App** (`/appointments/`)
**Purpose**: Manage medical/healthcare appointments

#### Model: `appointments`
```
Fields:
- id (UUID)
- user (FK to Users)
- date (DateField)
- time (TimeField)
- location (TextField)
- appointments_to (TextField) - "Appointments to"
- appointment_type (Choices: 13 types)
  * medical, regular, follow-up, emergency, annual, consultation
  * diagnostic, procedure, second_opinion, telemedicine, physical_exam
  * group_session, home_visit, virtual
- notes_or_details (TextField, nullable)
- reminded (Boolean, default False)
- created_at (auto)
```

#### API Endpoints:

| Method | Endpoint | Purpose | Auth | Query Params |
|--------|----------|---------|------|--------------|
| GET | `/appointments/all/` | List user appointments | IsAuthenticated | - |
| POST | `/appointments/all/` | Create appointment | IsAuthenticated | - |
| GET | `/appointments/<uuid>/` | Get appointment detail | IsAuthenticated | - |
| PUT | `/appointments/<uuid>/` | Update appointment | IsAuthenticated | - |
| DELETE | `/appointments/<uuid>/` | Delete appointment | IsAuthenticated | - |
| DELETE | `/appointments/all/<uuid>/` | Delete (alt route) | IsAuthenticated | - |

**Response Format**:
```json
{
  "status": true,
  "appointments": [{id, user, date, time, location, ...}]
}
```

---

### 3. **COMMUNITY App** (`/community/`)
**Purpose**: User-generated recipes, Q&A discussions

#### Models:

**Recipe**:
```
Fields:
- id (UUID)
- author (FK to Users, nullable)
- title (CharField, max 200)
- description (TextField)
- ingredients (TextField, one per line)
- instructions (TextField)
- created_at, updated_at
```

**Question**:
```
Fields:
- id (UUID)
- author (FK to Users, nullable)
- title (CharField, max 200)
- body (TextField)
- created_at, updated_at
- answers (reverse relation)
```

**Answer**:
```
Fields:
- id (UUID)
- question (FK, related_name='answers')
- author (FK to Users, nullable)
- body (TextField)
- created_at, updated_at
```

#### API Endpoints:

| Method | Endpoint | Purpose | Auth | Special |
|--------|----------|---------|------|---------|
| GET | `/community/recipes/` | List recipes | IsAuthenticated | Supports ?fields parameter |
| POST | `/community/recipes/` | Create recipe | IsAuthenticated | AI moderation check |
| GET | `/community/recipes/<uuid>/` | Recipe detail | IsAuthenticated | - |
| PUT | `/community/recipes/<uuid>/` | Update recipe | IsAuthenticated | Author only |
| DELETE | `/community/recipes/<uuid>/` | Delete recipe | IsAuthenticated | Author only |
| GET | `/community/questions/` | List questions | IsAuthenticated | Supports ?fields parameter |
| POST | `/community/questions/` | Create question | IsAuthenticated | - |
| GET | `/community/questions/<uuid>/` | Question detail | IsAuthenticated | - |
| PUT | `/community/questions/<uuid>/` | Update question | IsAuthenticated | Author only |
| DELETE | `/community/questions/<uuid>/` | Delete question | IsAuthenticated | Author only |
| GET | `/community/questions/<uuid>/answers/` | List answers | IsAuthenticated | - |
| POST | `/community/questions/<uuid>/answers/` | Add answer | IsAuthenticated | - |
| GET | `/community/answers/<uuid>/` | Answer detail | IsAuthenticated | - |
| PUT | `/community/answers/<uuid>/` | Update answer | IsAuthenticated | Author only |
| DELETE | `/community/answers/<uuid>/` | Delete answer | IsAuthenticated | Author only |

**AI Moderation Feature**:
- Uses OpenRouter AI to validate recipe content
- Checks: herbal relevance, safety, real/credible content
- Supports Arabic & English
- Requires APPROVE status before saving

---

### 4. **HERBS App** (`/herbs/`)
**Purpose**: Herbal remedies database and folklore

#### Models:

**Herbs**:
```
Fields:
- id (UUID)
- name (CharField, max 100)
- description (TextField)
- uses (TextField)
- benefits (TextField, nullable)
- harms (TextField, nullable)
- image_url (URLField, nullable)
```

**HerbsStories**:
```
Fields:
- id (UUID)
- herb (FK to Herbs)
- title (CharField, max 70)
- short_description (CharField, max 120)
- story (TextField)
- image_url (URLField, nullable)
```

#### API Endpoints:

| Method | Endpoint | Purpose | Auth |
|--------|----------|---------|------|
| GET | `/herbs/all/` | List all herbs | AllowAny |
| GET | `/herbs/herb/<uuid>/` | Get herb details | AllowAny |
| GET | `/herbs/stories/all/` | Get all herb stories | AllowAny |

**Response**: Array of herbs with all fields

---

### 5. **WEBSITE App** (Mixed) (`/`)
**Purpose**: AI chat, health tracking, medical records, documentation

#### Models:

**AIChatTickets**:
```
Fields:
- id (UUID)
- name (CharField, max 50)
- code (CharField, max 10, random generated)
- created_at
- Table: website_aichattickets (legacy mapping)
```

**AIChatHistory**:
```
Fields:
- id (UUID)
- ticket (FK to AIChatTickets)
- user_message (TextField)
- ai_response (TextField, nullable)
- created_at
- Table: website_aichathistory (legacy mapping)
```

**medicalTests**:
```
Fields:
- id (UUID)
- user (FK to Users)
- date (DateField)
- time (TimeField)
- title (CharField, max 255)
- subtitle (CharField, max 255)
- result (TextField)
- notes (TextField)
- created_at
- Table: website_medicaltests (legacy mapping)
```

**DailyStats**:
```
Fields:
- id (UUID)
- user (FK to Users)
- date (auto_now_add)
- sugar_level (FloatField, mg/dL)
- blood_pressure_systolic (IntegerField)
- blood_pressure_diastolic (IntegerField)
- notes (TextField, nullable)
- Table: health_dailystats (legacy mapping)
- Ordering: -date (latest first)
```

#### API Endpoints:

| Method | Endpoint | Purpose | Auth | Params |
|--------|----------|---------|------|--------|
| GET | `/ai/getNewTicket/` | Create chat ticket | IsAuthenticated | ?name |
| GET | `/ai/<code>/history/` | Get chat history | IsAuthenticated | - |
| POST | `/ai/chat/` | Send AI message | IsAuthenticated | {message, ticketCode} |
| POST | `/user/report/` | Generate health report | IsAuthenticated | - |
| GET | `/health/stats/` | Get daily stats | IsAuthenticated | ?fields |
| GET | `/health/stats/summary/` | Health summary | IsAuthenticated | - |
| GET | `/medicalTests/all/` | List medical tests | IsAuthenticated | ?fields |
| POST | `/medicalTests/all/` | Create test record | IsAuthenticated | - |
| PUT | `/medicalTests/all/<uuid>/` | Update test record | IsAuthenticated | - |
| GET | `/docs/` | API documentation | AllowAny | - |
| GET | `/` | API docs (root) | AllowAny | - |

**AI Chat Features**:
- Uses Meta Llama 4 (free model via OpenRouter)
- Context-aware using user profile data:
  - Name, age, weight, height, gender
  - Medical history, allergies, medications
- System prompt includes team info & ethical guidelines
- Emergency detection
- Maintains conversation history
- Bilingual (Arabic/English)
- Non-diagnostic (always recommends doctor consultation)

---

### 6. **CORE App** (Utilities only)
**Purpose**: Shared utilities, JWT helpers, OAuth integration

#### Key Functions in `utils.py`:

```python
# OAuth Token Exchange
exchange_code_github(code) → {id, login, name, email, avatar_url}
exchange_code_google(code) → {id_token: {payload: {...}}}
refresh_google_access_token(refresh_token)

# JWT & Authentication
getUserTokens(user) → {refresh, access}
get_client_ip(request)
get_user_agent(request) → {device_type, os, browser}

# Email
send_email(to, subject, message_text, is_html=False)

# Utilities
generate_code(length, codeType) → random code
default_expiry(ex=30) → expiration datetime
```

#### OAuth Configuration (MainVariables.py):
- Google OAuth: clientID, redirect_uri, auth URLs
- GitHub OAuth: clientID, clientSecret, auth URLs
- OpenRouter API key

---

## DATABASE RELATIONSHIPS

```
Users (extended Django User)
├── 1→1 → Django User
├── 1→N → appointments
├── 1→N → Recipe (author)
├── 1→N → Question (author)
├── 1→N → Answer (author)
├── 1→N → GoogleAuth
├── 1→N → GitHubAuth
├── 1→N → ResetPassword
├── 1→N → AIChatTickets (via history)
├── 1→N → AIChatHistory (via ticket)
├── 1→N → medicalTests
└── 1→N → DailyStats

Herbs
├── 1→N → HerbsStories

AIChatTickets
└── 1→N → AIChatHistory
```

---

## FRONTEND ARCHITECTURE

### Tech Stack
| Component | Version | Purpose |
|-----------|---------|---------|
| React | 19.1 | UI framework |
| React Router | 7.8 | Client-side routing |
| Axios | 1.12 | HTTP client with JWT interceptor |
| Formik + Yup | 2.4 / 1.7 | Form validation |
| Material-UI | 7.3 | Component library |
| Tailwind CSS | 4.1 | Utility styling |
| Recharts | 3.2 | Data visualization |
| react-markdown | 10.1 | Markdown rendering (AI responses) |
| react-hot-toast | 2.6 | Toast notifications |
| date-fns | 4.1 | Date utilities |

### Frontend Components

```
src/
├── App.jsx
├── index.css
├── main.jsx
├── context/
│   ├── AxiosInterceptor.jsx - JWT refresh on 401
│   ├── DataContext.jsx - Global data state
│   └── UserContext.jsx - User & token state
├── components/
│   ├── Appointments/
│   │   ├── AppointmentsList.jsx
│   │   └── AddAppointment.jsx
│   ├── Chatbot/
│   │   └── Chatbot.jsx
│   ├── Community/
│   │   ├── Recipe.jsx
│   │   ├── RecipeDetails.jsx
│   │   └── Questions/
│   ├── Dashboard/
│   │   ├── Profile.jsx
│   │   └── EditProfileInfo.jsx
│   ├── HerbDetails/
│   │   └── HerbDetails.jsx
│   ├── MedicalTests/
│   │   └── MedicalTests.jsx
│   ├── Report/
│   │   └── Report.jsx
│   ├── Login/ & Register/
│   ├── Navbar/ & Footer/
│   ├── Layout/
│   └── utils/
│       └── axiosInstance.js
└── assets/
```

### API Base URL & Response Format

**Base URL**: `https://healing-herb-api.zbackend.workers.dev/`

**Path Translation**:
- Frontend calls: `/api/v1/auth/login`
- Backend receives: `/auth/login`
- (Translation done by API gateway/proxy)

**Response Wrapper**:
Most endpoints wrap responses in a data property:
```javascript
// Frontend expects:
const { data: { data } } = await api.get('/api/v1/appointments');
// Which is: { data: { appointments: [...] } }
```

### Frontend API Calls Summary

#### Authentication
```
POST /api/v1/auth/register - Register new user
POST /api/v1/auth/login - Login (returns access_token, refresh_token)
GET /api/v1/auth/me - Get profile
PUT /api/v1/auth/me - Update profile
POST /api/v1/auth/refresh - Refresh access token
```

#### Appointments
```
GET /api/v1/appointments - List all
POST /api/v1/appointments - Create
DELETE /api/v1/appointments/<id> - Delete
```

#### Community
```
GET /api/v1/recipes - List
POST /api/v1/recipes - Create
GET /api/v1/recipes/<id> - Detail
GET /api/v1/questions - List
POST /api/v1/questions - Create
GET /api/v1/questions/<id> - Detail
GET /api/v1/questions/<id>/answers - Get answers
POST /api/v1/questions/<id>/answers - Add answer
```

#### AI Chatbot
```
GET /api/v1/ai/history - Chat history
POST /api/v1/ai/chat - Send message
```

#### Health & Medical
```
GET /api/v1/medical-tests - List tests
GET /api/v1/health/stats - Daily stats
GET /api/v1/health/stats/summary - Summary
```

#### Herbs
```
GET /api/v1/herbs/<id> - Herb details
```

#### Reports
```
GET /api/v1/reports/health/html - Generate HTML report
```

---

## KEY SECURITY CONSIDERATIONS

### Current Setup (⚠️ Issues):
1. **DEBUG = True** - Stack traces exposed in production
2. **ALLOWED_HOSTS = ["*"]** - No host filtering
3. **API Keys Exposed** - OpenRouter key in settings.py
4. **CORS AllowAll** - No origin restriction
5. **Secrets in Code** - Email password, OAuth secrets hardcoded
6. **SQLite in Production** - Not suitable for scaling

### Authentication Flow:
1. User logs in → Django creates JWT (access + refresh)
2. Frontend stores both tokens in localStorage
3. Axios interceptor adds `Authorization: Bearer <access_token>` to all requests
4. On 401 response → refresh token automatically
5. On logout → refresh token added to blacklist

---

## THIRD-PARTY INTEGRATIONS

### 1. **OpenRouter AI** (https://openrouter.ai)
- **Purpose**: AI chat responses, recipe moderation
- **Model**: Meta Llama 4 (free tier)
- **Features**:
  - Context-aware responses using user health data
  - Recipe validation
  - Multiple language support
- **API Key**: In settings.py (⚠️ exposed)

### 2. **Google OAuth2**
- **Endpoints**: 
  - Auth: https://accounts.google.com/o/oauth2/v2/auth
  - Token: https://oauth2.googleapis.com/token
- **Scopes**: profile, email
- **Callback**: `/auth/oauth/google/callback/`

### 3. **GitHub OAuth2**
- **Endpoints**:
  - Auth: https://github.com/login/oauth/authorize
  - Token: https://github.com/login/oauth/access_token
- **User API**: https://api.github.com/user
- **Callback**: `/auth/oauth/github/callback/`

### 4. **Gmail SMTP** (Email)
- **Host**: smtp.gmail.com:587
- **Auth**: healingherbproject@gmail.com / app-specific password
- **Purpose**: Password reset emails, notifications

---

## MIDDLEWARE & AUTHENTICATION

### Django Middleware Stack:
1. CorsMiddleware - Handle CORS
2. SecurityMiddleware - Security headers
3. SessionMiddleware - Session management
4. CSRFMiddleware - CSRF protection
5. AuthenticationMiddleware - User identification
6. MessageMiddleware - Message framework
7. ClickJackingMiddleware - XFrame protection
8. **CustomMiddleware**: AutoLogoutMiddleware - JWT validation

### JWT Configuration:
```python
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=30),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "AUTH_HEADER_TYPES": ("Bearer",),
}
```

---

## DATA MODELS OVERVIEW

### User-Related
- **Users**: Profile data beyond standard Django User
- **GoogleAuth**: OAuth token storage (google-specific)
- **GitHubAuth**: OAuth token storage (github-specific)
- **ResetPassword**: Token-based password reset

### Healthcare
- **appointments**: Doctor/healthcare appointments
- **medicalTests**: Lab/medical test records
- **DailyStats**: Health metrics tracking

### Community
- **Recipe**: User-contributed herbal recipes
- **Question**: Community Q&A questions
- **Answer**: Q&A responses

### Reference
- **Herbs**: Static herbal remedies database
- **HerbsStories**: Folklore/historical stories

### Chat
- **AIChatTickets**: Chat session tickets
- **AIChatHistory**: Chat message history

---

## WHAT NEEDS TO BE MIGRATED TO FLASK

### High Priority (Core Functionality)
1. ✅ User authentication & JWT system → Flask-JWT-Extended
2. ✅ All 40+ API endpoints → Flask-RESTful or Blueprint routes
3. ✅ Database models → Flask-SQLAlchemy with proper schema
4. ✅ OAuth2 flows (Google, GitHub) → authlib or Flask-OAuth
5. ✅ Email service → Flask-Mail
6. ✅ CORS handling → Flask-CORS
7. ✅ Request validation → Marshmallow or Pydantic

### Medium Priority
8. ✅ AI integration → Keep OpenRouter, adapt prompts
9. ✅ Token blacklist → Redis or database-backed
10. ✅ API documentation → Flask-RESTX or Flasgger
11. ✅ Middleware → Flask before_request hooks
12. ✅ Serializers/response formatting

### Lower Priority
13. ✅ Logging & error handling
14. ✅ File uploads (media/images)
15. ✅ Background tasks (if needed)
16. ✅ Caching

### Frontend Changes (Minimal)
- No changes needed if API endpoints remain same
- Just point to new Flask server URL
- Response format must match (nested `data` property)

---

## ARCHITECTURE SUMMARY

```
┌─────────────────────────────────────────────────────────┐
│                  REACT FRONTEND (Vite)                  │
│  (Appointments, Community, Chatbot, Health, Herbs)      │
└──────────────────────┬──────────────────────────────────┘
                       │ HTTP (Axios)
                       │ /api/v1/*
                       ▼
┌─────────────────────────────────────────────────────────┐
│            API GATEWAY / REVERSE PROXY                   │
│  (Path translation: /api/v1/* → /*)                     │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│  DJANGO REST API (Currently) → FLASK (Target)           │
├─────────────────────────────────────────────────────────┤
│ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐     │
│ │ Auth Module  │ │ Appointments │ │  Community   │     │
│ │ (JWT, OAuth) │ │ (CRUD, List) │ │ (Recipes Q&A)│     │
│ └──────────────┘ └──────────────┘ └──────────────┘     │
│ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐     │
│ │    Herbs     │ │ AI Chatbot   │ │Health Tracking│    │
│ │  (Database)  │ │  (OpenRouter)│ │ (Tests/Stats) │     │
│ └──────────────┘ └──────────────┘ └──────────────┘     │
└──────────────────────┬──────────────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        ▼              ▼              ▼
    ┌─────────┐  ┌──────────┐  ┌──────────────┐
    │SQLAlchemy   │ OpenRouter   │ Google/GitHub│
    │(SQLite) │  │  API      │  │  OAuth Servers
    └─────────┘  └──────────┘  └──────────────┘
```

---

## DEPLOYMENT NOTES

**Current Frontend Deployment**: GitHub Pages
- Base URL: `https://healing-herb-api.zbackend.workers.dev/`
- Using Cloudflare Workers as API proxy

**Backend**: Python/Django server (location unknown, possibly PythonAnywhere or similar)

**Migration Considerations**:
- Must maintain same API contract
- Response format must match
- CORS setup identical
- JWT configuration must be compatible
- Redirect URIs for OAuth need updating
- Email configuration required

---

## CRITICAL FINDINGS

1. **No API versioning** - Single version, path prefix is just middleware
2. **Token format issues** - Frontend expects `access_token`, backend returns `access`
3. **Response inconsistency** - Some endpoints have nested `data` wrappers, others don't
4. **AI key exposure** - OpenRouter API key in settings (needs env vars)
5. **CORS too permissive** - Should restrict to known origins
6. **No rate limiting** - Could be abused
7. **No request validation** - Input validation needed
8. **Auto-logout middleware** - Might interfere with some requests
9. **Table name mapping** - Legacy table names hardcoded in models
10. **Mixed concerns** - website app handles too many unrelated features

---

Generated: May 24, 2026
Total Endpoints: 40+
Django Apps: 6
Frontend Components: 20+
Database Models: 12
