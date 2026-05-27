# 🛠️ Healing Herbs - Local Development & Debugging Guide

## Quick Start (Localhost)

### Prerequisites
- Python 3.11+
- Node.js 18+
- Git

### Setup Backend

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file for development
cp .env.example .env

# Initialize database
flask db upgrade

# Start backend server (development)
python run.py
# Server runs on: http://localhost:5000
```

### Setup Frontend

```bash
cd frontend

# Install dependencies
npm install --legacy-peer-deps

# Create .env file for development
cp .env.development .env

# Start development server
npm run dev
# App runs on: http://localhost:5173
```

---

## Development Workflow

### Running Both Servers

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
python run.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

### Testing During Development

#### Backend
```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_auth.py

# Run with coverage
pytest --cov=app

# Run with verbose output
pytest -v

# Run single test
pytest tests/test_auth.py::test_login_success
```

#### Frontend
```bash
# Run linter
npm run lint

# Fix linting issues
npx eslint . --fix

# Build for testing
npm run build

# Preview production build
npm run preview
```

---

## Debugging

### Backend Debugging with Breakpoints

#### Using pdb (Python Debugger)
```python
# In your code:
import pdb; pdb.set_trace()

# Then interact in terminal:
# n = next line
# s = step into
# c = continue
# p variable_name = print variable
```

#### Using VS Code Debugger
```json
// .vscode/launch.json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Flask Backend",
            "type": "python",
            "request": "launch",
            "module": "flask",
            "env": {
                "FLASK_APP": "run.py",
                "FLASK_ENV": "development",
                "FLASK_DEBUG": "1"
            },
            "args": ["run"],
            "jinja": true
        }
    ]
}
```

### Frontend Debugging

#### Browser DevTools
- **Chrome/Edge**: F12
- **Firefox**: F12
- Elements tab: Inspect HTML
- Console: JavaScript errors and logs
- Network: See API calls and responses
- Sources: Set breakpoints and debug

#### React Developer Tools
1. Install React DevTools browser extension
2. Inspect React component hierarchy
3. Check props and state in real-time
4. Profile component performance

#### Debugging API Calls
```javascript
// Check network tab in DevTools
// or add logging in axiosInstance.js:

api.interceptors.response.use(
  response => {
    console.log('✅ Response:', response.config.url, response.status);
    return response;
  },
  error => {
    console.error('❌ Error:', error.config.url, error.response?.status);
    return Promise.reject(error);
  }
);
```

---

## Database Management

### Initialize Database
```bash
cd backend

# Create migration (if schema changes)
flask db migrate -m "Description of changes"

# Apply migration
flask db upgrade

# Downgrade migration
flask db downgrade
```

### Access Database Directly
```bash
cd backend

# SQLite (development)
sqlite3 app.db

# View tables
.tables

# Query data
SELECT * FROM users;

# PostgreSQL (production)
psql -U username -d healing_herbs
```

---

## Environment Variables

### Frontend (.env.development)
```
VITE_API_BASE_URL=http://localhost:5000
VITE_APP_NAME=Healing Herbs Dev
VITE_DEFAULT_LANGUAGE=ar
VITE_DEBUG=true
```

### Backend (.env)
```
FLASK_ENV=development
FLASK_APP=run.py
DEBUG=true

DATABASE_URL=sqlite:///app.db
JWT_SECRET_KEY=dev-secret-key
SECRET_KEY=dev-key

# For testing with external APIs
GEMINI_API_KEY=your-test-key
```

---

## Common Issues & Solutions

### Issue: CORS Error
**Problem**: Frontend can't communicate with backend
```
Access to XMLHttpRequest at 'http://localhost:5000/api/v1/...'
```

**Solution**:
1. Check if backend is running: `http://localhost:5000`
2. Verify `CORS_ORIGINS` in backend config includes frontend URL
3. In development, you can set `CORS_ORIGINS=*` (development only!)

### Issue: Port Already in Use
**Problem**: `Address already in use`

**Solution**:
```bash
# Find process using port 5000
lsof -i :5000  # Mac/Linux
netstat -ano | findstr :5000  # Windows

# Kill process
kill -9 <PID>  # Mac/Linux
taskkill /PID <PID> /F  # Windows

# Or use different port
FLASK_PORT=5001 python run.py
```

### Issue: Database Lock
**Problem**: `database is locked`

**Solution**:
```bash
# Remove app.db and reinitialize
rm backend/app.db
cd backend
flask db upgrade
```

### Issue: Module Not Found
**Problem**: `ModuleNotFoundError`

**Solution**:
```bash
# Activate virtual environment
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: npm Peer Dependency Warnings
**Problem**: Warning about peer dependencies

**Solution**:
```bash
npm install --legacy-peer-deps
```

---

## Performance Testing

### Frontend Performance
```bash
# Lighthouse audit
npm run build
npm run preview
# Then use Chrome DevTools -> Lighthouse

# Bundle analysis
npm run build
# Check dist/ folder size
du -sh frontend/dist
```

### Backend Performance
```bash
# Load testing with Apache Bench
ab -n 100 -c 10 http://localhost:5000/api/v1/auth/me

# Using locust for more complex scenarios
pip install locust
# Create locustfile.py and run load tests
```

---

## Useful Commands

### Backend
```bash
# Activate virtual environment
source venv/bin/activate

# Install new package
pip install package-name

# Export requirements
pip freeze > requirements.txt

# Flask shell for testing
flask shell
>>> from app.models import User
>>> users = User.query.all()

# Reset database completely
rm app.db
flask db upgrade
```

### Frontend
```bash
# Install package
npm install package-name

# Update packages
npm update

# Check outdated packages
npm outdated

# Audit security
npm audit
npm audit fix

# Clean install
rm -rf node_modules package-lock.json
npm install --legacy-peer-deps
```

---

## Browser DevTools Tips

### Network Inspection
1. Open DevTools (F12)
2. Go to Network tab
3. Reload page
4. Click on API requests to see:
   - Request headers
   - Request body
   - Response body
   - Response headers

### Console for Testing
```javascript
// Test API endpoints
fetch('http://localhost:5000/api/v1/auth/me', {
    headers: {
        'Authorization': 'Bearer ' + localStorage.getItem('access_token')
    }
}).then(r => r.json()).then(console.log)

// Check token
localStorage.getItem('access_token')

// Clear storage
localStorage.clear()
```

---

## VS Code Extensions (Recommended)

- **Python**: Python + Pylance
- **Flask**: Flask-specific syntax highlighting
- **ES Lint**: JavaScript linting
- **Prettier**: Code formatter
- **React Developer Tools**: React debugging
- **REST Client**: Test API endpoints in VS Code
- **Thunder Client**: Alternative to Postman

---

## Testing API Endpoints Locally

### Using VS Code REST Client

Create file: `api-test.http`

```http
### Test Login
POST http://localhost:5000/api/v1/auth/login
Content-Type: application/json

{
    "email": "test@example.com",
    "password": "password123"
}

### Test Protected Endpoint
GET http://localhost:5000/api/v1/auth/me
Authorization: Bearer YOUR_ACCESS_TOKEN_HERE

### Test Create Recipe (as authenticated user)
POST http://localhost:5000/api/v1/recipes
Authorization: Bearer YOUR_ACCESS_TOKEN_HERE
Content-Type: application/json

{
    "title": "Test Recipe",
    "description": "Description",
    "ingredients": "Ingredients",
    "instructions": "Instructions"
}
```

Then click "Send Request" above each request.

---

## Git Workflow

```bash
# Create new feature branch
git checkout -b feature/language-switcher

# Make changes and commit
git add .
git commit -m "feat: add language switcher component"

# Push to remote
git push origin feature/language-switcher

# Create pull request on GitHub
# After review, merge to main

# Update local main
git checkout main
git pull origin main

# Clean up
git branch -d feature/language-switcher
```

---

## Continuous Integration Tips

### Pre-commit Checks
```bash
# Run tests before committing
npm run lint
pytest

# Or use pre-commit hook
# Create .git/hooks/pre-commit file
```

### Code Style
```bash
# Format Python
black .
isort .

# Format JavaScript
npx prettier --write .
```

