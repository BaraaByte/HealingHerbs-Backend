# API ENDPOINTS REFERENCE - Complete List

## Format
- **Endpoint**: Path and method
- **Auth**: Required permission level  
- **Request**: Expected body/query parameters
- **Response**: Example response structure
- **Status Codes**: Success/error codes
- **Notes**: Migration considerations

---

## AUTHENTICATION ENDPOINTS

### 1. Register
- **Endpoint**: `POST /auth/register/`
- **Auth**: AllowAny
- **Request**:
```json
{
  "username": "string (3-20 chars)",
  "email": "string (valid email)",
  "password": "string (6+ chars, alphanumeric)",
  "first_name": "string",
  "last_name": "string",
  "age": "integer",
  "height": "float (cm)",
  "weight": "float (kg)",
  "gender": "male|female",
  "diseases": "string (optional)",
  "allergies": "string (optional)",
  "medications": "string (optional)"
}
```
- **Response** (201):
```json
{
  "status": true,
  "message": "Registration successful",
  "tokens": {
    "refresh": "eyJ...",
    "access": "eyJ..."
  }
}
```
- **Notes**: Creates both Django User and extended Users profile

### 2. Login
- **Endpoint**: `POST /auth/login/`
- **Auth**: AllowAny
- **Request**:
```json
{
  "username": "string",
  "password": "string"
}
```
- **Response** (200):
```json
{
  "status": true,
  "message": "User logged in successfully",
  "tokens": {
    "access": "eyJ...",
    "refresh": "eyJ..."
  }
}
```
- **Notes**: Custom TokenObtainPairView, returns nested response

### 3. Token Refresh
- **Endpoint**: `POST /auth/token/refresh/`
- **Auth**: AllowAny
- **Request**:
```json
{
  "refresh": "eyJ..."
}
```
- **Response** (200):
```json
{
  "access": "eyJ...",
  "refresh": "eyJ..."
}
```

### 4. Token Verify
- **Endpoint**: `POST /auth/token/verify/`
- **Auth**: AllowAny
- **Request**:
```json
{
  "token": "eyJ..."
}
```
- **Response** (200): `{}`

### 5. Logout
- **Endpoint**: `POST /auth/logout/`
- **Auth**: IsAuthenticated
- **Request**:
```json
{
  "refresh": "eyJ..."
}
```
- **Response** (205):
```json
{
  "message": "User logged out successfully"
}
```
- **Notes**: Adds refresh token to blacklist

### 6. OAuth Redirect
- **Endpoint**: `GET /auth/oauth/<provider>/`
- **Auth**: AllowAny
- **Query Params**:
  - `provider`: "google" or "github"
  - `operator`: "login" or "register"
  - `red`: (optional) redirect URL after auth
- **Response**:
```json
{
  "status": true,
  "google_url": "https://accounts.google.com/o/oauth2/v2/auth?..."
}
```
- **Notes**: Base64-encoded state with operator info

### 7. OAuth Callback
- **Endpoint**: `GET /auth/oauth/<provider>/callback/`
- **Auth**: AllowAny
- **Query Params**:
  - `code`: Authorization code from provider
  - `state`: Base64-encoded state
- **Response**:
```json
{
  "status": true,
  "message": "Login/Registration successful",
  "tokens": {
    "refresh": "eyJ...",
    "access": "eyJ..."
  },
  "redirect_to": "https://..."
}
```

### 8. Reset Password Request
- **Endpoint**: `POST /auth/account/resetPassword/`
- **Auth**: AllowAny
- **Request**:
```json
{
  "email": "user@example.com"
}
```
- **Response** (200):
```json
{
  "status": true,
  "message": "E-mail sent successfully"
}
```

### 9. Reset Password Confirm
- **Endpoint**: `PATCH /auth/account/resetPasswordConfirm/`
- **Auth**: AllowAny
- **Request**:
```json
{
  "email": "user@example.com",
  "UUID": "uuid-of-reset-token",
  "token": "reset-token",
  "newPassword": "new-password"
}
```
- **Response** (200): `{}`

### 10. Get User Profile
- **Endpoint**: `GET /auth/account/userProfile/`
- **Auth**: IsAuthenticated
- **Response** (200):
```json
{
  "status": true,
  "user": {
    "name": {"first": "John", "last": "Doe"},
    "age": 30,
    "gender": "male",
    "diseases": "Diabetes",
    "allergies": "Peanuts",
    "medications": "Metformin",
    "height": 180,
    "weight": 75
  }
}
```

### 11. Update User Profile
- **Endpoint**: `PUT /auth/account/userProfile/`
- **Auth**: IsAuthenticated
- **Request** (partial):
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "age": 30,
  "height": 180,
  "weight": 75,
  "gender": "male",
  "diseases": "Diabetes",
  "allergies": "Peanuts",
  "medications": "Metformin"
}
```
- **Response** (200):
```json
{
  "status": true,
  "message": "Profile updated successfully"
}
```

---

## APPOINTMENTS ENDPOINTS

### 1. List Appointments
- **Endpoint**: `GET /appointments/all/`
- **Auth**: IsAuthenticated
- **Response** (200):
```json
{
  "status": true,
  "appointments": [
    {
      "id": "uuid",
      "user": "uuid",
      "date": "2024-05-24",
      "time": "14:30:00",
      "location": "Hospital ABC",
      "appointments_to": "Dr. Smith",
      "appointment_type": "medical",
      "notes_or_details": "Consultation",
      "reminded": false,
      "created_at": "2024-05-24T10:00:00Z"
    }
  ]
}
```

### 2. Create Appointment
- **Endpoint**: `POST /appointments/all/`
- **Auth**: IsAuthenticated
- **Request**:
```json
{
  "date": "2024-05-24",
  "time": "14:30",
  "location": "Hospital ABC",
  "appointments_to": "Dr. Smith",
  "appointment_type": "medical|regular|follow-up|...",
  "notes_or_details": "Consultation"
}
```
- **Response** (201):
```json
{
  "status": true,
  "appointment": { /* appointment object */ }
}
```

### 3. Get Appointment Detail
- **Endpoint**: `GET /appointments/<uuid>/`
- **Auth**: IsAuthenticated
- **Response** (200):
```json
{
  "status": true,
  "appointment": { /* appointment object */ }
}
```

### 4. Update Appointment
- **Endpoint**: `PUT /appointments/<uuid>/`
- **Auth**: IsAuthenticated
- **Request**: (partial) Any of appointment fields
- **Response** (200):
```json
{
  "status": true,
  "appointment": { /* updated appointment */ }
}
```

### 5. Delete Appointment
- **Endpoint**: `DELETE /appointments/<uuid>/`
- **Auth**: IsAuthenticated
- **Response** (200):
```json
{
  "status": true,
  "message": "Appointment deleted successfully"
}
```

### 6. Delete Appointment (Alt)
- **Endpoint**: `DELETE /appointments/all/<uuid>/`
- **Auth**: IsAuthenticated
- **Response** (200): Same as above

---

## COMMUNITY ENDPOINTS

### RECIPES

#### List Recipes
- **Endpoint**: `GET /community/recipes/`
- **Auth**: IsAuthenticated
- **Query Params**: `fields=id,title,description,author,created_at`
- **Response**:
```json
{
  "status": true,
  "recipes": [
    {
      "id": "uuid",
      "author": "User Name",
      "title": "Ginger Tea",
      "description": "Soothing herbal tea",
      "ingredients": "Ginger\nHoney\nWater",
      "instructions": "Boil water...",
      "created_at": "2024-05-24T10:00:00Z",
      "updated_at": "2024-05-24T10:00:00Z"
    }
  ]
}
```

#### Create Recipe
- **Endpoint**: `POST /community/recipes/`
- **Auth**: IsAuthenticated
- **Request**:
```json
{
  "title": "Recipe Name",
  "description": "Description",
  "ingredients": "Ingredient1\nIngredient2",
  "instructions": "Step 1\nStep 2"
}
```
- **Response** (201):
```json
{
  "status": true,
  "recipe": { /* recipe object */ }
}
```
- **Notes**: Recipe goes through AI moderation check via OpenRouter

#### Get Recipe Detail
- **Endpoint**: `GET /community/recipes/<uuid>/`
- **Auth**: IsAuthenticated
- **Response**:
```json
{
  "status": true,
  "recipe": { /* recipe object */ }
}
```

#### Update Recipe
- **Endpoint**: `PUT /community/recipes/<uuid>/`
- **Auth**: IsAuthenticated (author only)
- **Request**: (partial) Recipe fields
- **Response**: Updated recipe

#### Delete Recipe
- **Endpoint**: `DELETE /community/recipes/<uuid>/`
- **Auth**: IsAuthenticated (author only)
- **Response**:
```json
{
  "status": true,
  "message": "Recipe deleted"
}
```

### QUESTIONS

#### List Questions
- **Endpoint**: `GET /community/questions/`
- **Auth**: IsAuthenticated
- **Query Params**: `fields=id,title,body,author,created_at`
- **Response**:
```json
{
  "status": true,
  "questions": [
    {
      "id": "uuid",
      "author": "User Name",
      "title": "Question Title",
      "body": "Question body",
      "created_at": "2024-05-24T10:00:00Z",
      "updated_at": "2024-05-24T10:00:00Z"
    }
  ]
}
```

#### Create Question
- **Endpoint**: `POST /community/questions/`
- **Auth**: IsAuthenticated
- **Request**:
```json
{
  "title": "Question Title",
  "body": "Question body"
}
```
- **Response** (201): Question object

#### Get Question Detail
- **Endpoint**: `GET /community/questions/<uuid>/`
- **Response**: Question object

#### Update Question
- **Endpoint**: `PUT /community/questions/<uuid>/`
- **Auth**: IsAuthenticated (author only)

#### Delete Question
- **Endpoint**: `DELETE /community/questions/<uuid>/`
- **Auth**: IsAuthenticated (author only)

### ANSWERS

#### List Answers
- **Endpoint**: `GET /community/questions/<question_uuid>/answers/`
- **Auth**: IsAuthenticated
- **Response**:
```json
{
  "status": true,
  "answers": [
    {
      "id": "uuid",
      "author": "User Name",
      "body": "Answer body",
      "created_at": "2024-05-24T10:00:00Z"
    }
  ]
}
```

#### Create Answer
- **Endpoint**: `POST /community/questions/<question_uuid>/answers/`
- **Auth**: IsAuthenticated
- **Request**:
```json
{
  "body": "Answer body"
}
```
- **Response** (201): Answer object

#### Get Answer Detail
- **Endpoint**: `GET /community/answers/<uuid>/`
- **Response**: Answer object

#### Update Answer
- **Endpoint**: `PUT /community/questions/<question_uuid>/answers/<uuid>/`
- **Auth**: IsAuthenticated (author only)

#### Delete Answer
- **Endpoint**: `DELETE /community/answers/<uuid>/`
- **Auth**: IsAuthenticated (author only)

---

## HERBS ENDPOINTS

#### List All Herbs
- **Endpoint**: `GET /herbs/all/`
- **Auth**: AllowAny
- **Response**:
```json
[
  {
    "id": "uuid",
    "name": "Ginger",
    "description": "...",
    "uses": "...",
    "benefits": "...",
    "harms": "...",
    "image_url": "https://..."
  }
]
```

#### Get Herb Detail
- **Endpoint**: `GET /herbs/herb/<uuid>/`
- **Auth**: AllowAny
- **Response**: Single herb object

#### List Herb Stories
- **Endpoint**: `GET /herbs/stories/all/`
- **Auth**: AllowAny
- **Response**:
```json
[
  {
    "id": "uuid",
    "herb": "uuid",
    "title": "Story Title",
    "short_description": "...",
    "story": "...",
    "image_url": "..."
  }
]
```

---

## AI CHAT ENDPOINTS

#### Create New Chat Ticket
- **Endpoint**: `GET /ai/getNewTicket/`
- **Auth**: IsAuthenticated
- **Query Params**: `name=string`
- **Response** (201):
```json
{
  "status": true,
  "ticket": {
    "name": "Chat Name",
    "code": "ABC123XYZ1"
  }
}
```
- **Notes**: Returns random 10-char code

#### Get Chat History
- **Endpoint**: `GET /ai/<code>/history/`
- **Auth**: IsAuthenticated
- **Response**:
```json
{
  "status": true,
  "ticket": {
    "id": "uuid",
    "code": "ABC123XYZ1",
    "history": [
      {
        "user_message": "...",
        "ai_response": "...",
        "created_at": "..."
      }
    ]
  }
}
```

#### Send Chat Message
- **Endpoint**: `POST /ai/chat/`
- **Auth**: IsAuthenticated
- **Request**:
```json
{
  "message": "User message",
  "ticketCode": "ABC123XYZ1"
}
```
- **Response** (200):
```json
{
  "status": true,
  "reply": "AI response text"
}
```
- **Notes**: 
  - Uses Meta Llama 4 free model via OpenRouter
  - Context includes full user profile data
  - Maintains conversation history
  - Saves message to AIChatHistory

---

## HEALTH/MEDICAL ENDPOINTS

#### Create Medical Test
- **Endpoint**: `POST /medicalTests/all/`
- **Auth**: IsAuthenticated
- **Request**:
```json
{
  "date": "2024-05-24",
  "time": "14:30:00",
  "title": "Blood Test",
  "subtitle": "Monthly Check",
  "result": "Results description",
  "notes": "Additional notes"
}
```
- **Response** (201):
```json
{
  "status": true,
  "message": "Medical test created successfully",
  "medicalTest": { /* test object */ }
}
```

#### List Medical Tests
- **Endpoint**: `GET /medicalTests/all/`
- **Auth**: IsAuthenticated
- **Query Params**: `fields=id,date,time,title,result`
- **Response**:
```json
{
  "status": true,
  "medicalTests": [
    {
      "id": "uuid",
      "date": "2024-05-24",
      "time": "14:30:00",
      "title": "Blood Test",
      "subtitle": "Monthly Check",
      "result": "...",
      "notes": "...",
      "created_at": "..."
    }
  ]
}
```

#### Update Medical Test
- **Endpoint**: `PUT /medicalTests/all/<uuid>/`
- **Auth**: IsAuthenticated
- **Request**: (partial) Test fields
- **Response**: Updated test object

#### Get Daily Stats
- **Endpoint**: `GET /health/stats/`
- **Auth**: IsAuthenticated
- **Query Params**: `fields=id,date,sugar_level,blood_pressure_systolic,...`
- **Response**:
```json
{
  "status": true,
  "stats": [
    {
      "id": "uuid",
      "date": "2024-05-24",
      "sugar_level": 120.5,
      "blood_pressure_systolic": 120,
      "blood_pressure_diastolic": 80,
      "notes": "..."
    }
  ]
}
```

#### Get Health Summary
- **Endpoint**: `GET /health/stats/summary/`
- **Auth**: IsAuthenticated
- **Response**: Aggregated health statistics

#### Generate Health Report
- **Endpoint**: `POST /user/report/`
- **Auth**: IsAuthenticated
- **Response**: HTML report (content-type: text/html)

---

## DOCUMENTATION ENDPOINT

#### API Documentation
- **Endpoint**: `GET /docs/` or `GET /`
- **Auth**: AllowAny
- **Response**: HTML API documentation page

---

## STATUS CODES SUMMARY

| Code | Meaning | Common Endpoints |
|------|---------|------------------|
| 200 | OK | GET, PUT, PATCH, POST |
| 201 | Created | POST (object creation) |
| 205 | Reset Content | logout |
| 400 | Bad Request | Validation errors |
| 401 | Unauthorized | Missing/invalid token |
| 403 | Forbidden | Not owner, OAuth error |
| 404 | Not Found | Resource doesn't exist |
| 409 | Conflict | User already exists |
| 500 | Server Error | Internal error |

---

## MIGRATION CHECKLIST

- [ ] JWT token generation & verification (Flask-JWT-Extended)
- [ ] OAuth2 flows (authlib)
- [ ] Response wrapper format (all responses need `{status, ...}`)
- [ ] Token blacklist mechanism (Redis or database)
- [ ] Email integration (Flask-Mail)
- [ ] AI OpenRouter integration (keep existing)
- [ ] CORS setup (Flask-CORS)
- [ ] Request validation (Marshmallow/Pydantic)
- [ ] Database migration (SQLAlchemy)
- [ ] Middleware for auto-logout
- [ ] Error handling & logging
- [ ] Test coverage
