# 🚀 Healing Herbs - Quick Start Guide

## What Was Updated

This comprehensive update includes:

### ✅ **Frontend Improvements**
1. **Console.logs Removed** - All debug statements cleaned
2. **i18n Setup** - Full Arabic/English translation support (Arabic default)
3. **Language Switcher** - New header component to switch languages
4. **Guest Restrictions** - Guests can only VIEW content, not POST
5. **Auth Modal** - Beautiful modal for unauthorized actions
6. **Environment Configuration** - Dynamic API URL configuration
7. **Security** - Updated token handling with environment-based API endpoints
8. **Dependencies** - Added i18next and react-i18next

### ✅ **Backend Improvements**
1. **.env Configuration** - Development and production environment files
2. **Security Hardening** - Warnings and guides for production deployment
3. **CORS Configuration** - Proper origin whitelisting
4. **Rate Limiting** - Ready for Redis integration
5. **Production Documentation** - Complete security and deployment guides

### ✅ **Documentation**
1. **Security & Production Guide** - Complete security checklist
2. **Production Optimization Guide** - Performance and deployment strategies
3. **Local Development Guide** - Debugging and testing instructions
4. **Architecture Documentation** - How everything works together

---

## Getting Started (5 Minutes)

### Prerequisites
- Node.js 18+
- Python 3.11+
- Git

### Start Backend

```bash
cd backend

# Windows:
python -m venv venv
venv\Scripts\activate

# Mac/Linux:
python3 -m venv venv
source venv/bin/activate

# Install and run
pip install -r requirements.txt
python run.py
```

✅ Backend running on: **http://localhost:5000**

### Start Frontend

```bash
cd frontend
npm install --legacy-peer-deps
npm run dev
```

✅ Frontend running on: **http://localhost:5173**

---

## Key Features

### 🌐 Bilingual Interface
- **Default**: Arabic (العربية)
- **Switchable**: English (English)
- Located in header navbar
- Automatically saves preference

### 🔒 Permission System
**For Authenticated Users:**
- ✅ Can create recipes
- ✅ Can ask questions
- ✅ Can answer questions
- ✅ Can view all content

**For Guest Users:**
- ✅ Can only VIEW recipes
- ✅ Can only VIEW questions
- ✅ Can only VIEW answers
- ❌ Cannot post anything
- Shows modal prompting to sign in

### 🧹 Clean Code
- No console.logs in production code
- Environment-based configuration
- Proper error handling
- Optimized performance

---

## Environment Configuration

### Frontend (.env)
```
VITE_API_BASE_URL=http://localhost:5000
VITE_APP_NAME=Healing Herbs
VITE_DEFAULT_LANGUAGE=ar
VITE_DEBUG=true  # Set to false in production
```

### Backend (.env)
```
FLASK_ENV=development
FLASK_APP=run.py
DEBUG=true

DATABASE_URL=sqlite:///app.db
JWT_SECRET_KEY=dev-secret-key
SECRET_KEY=dev-key

CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

---

## File Structure

### New Files Added
```
frontend/
├── .env.example              # Example env file
├── .env.development          # Development env
├── .env.production          # Production env
├── src/
│   ├── i18n/                # NEW: Internationalization
│   │   ├── config.js
│   │   └── locales/
│   │       ├── ar.json      # Arabic translations
│   │       └── en.json      # English translations
│   └── components/
│       ├── LanguageSwitcher/  # NEW: Language switcher
│       └── AuthRequiredModal/  # NEW: Auth modal
└── production-build.sh       # NEW: Production build script

backend/
├── .env.example              # Example env file
├── .env.production          # Production env
└── production-setup.sh       # NEW: Production setup script

Root/
├── SECURITY_AND_PRODUCTION_GUIDE.md  # NEW
├── PRODUCTION_OPTIMIZATION_GUIDE.md   # NEW
└── LOCALHOST_DEBUG_GUIDE.md           # NEW
```

---

## Testing

### Frontend
```bash
cd frontend
npm run lint        # Check code style
npm run build       # Build for production
npm run preview     # Test production build
```

### Backend
```bash
cd backend
pytest              # Run all tests
pytest --cov=app    # Test with coverage
```

---

## Production Deployment

### Prerequisites
1. Generate new secret keys (see SECURITY_AND_PRODUCTION_GUIDE.md)
2. Set FLASK_ENV=production
3. Use PostgreSQL instead of SQLite
4. Set up Redis for rate limiting
5. Enable HTTPS/SSL
6. Configure CORS_ORIGINS for your domain

### Build for Production
```bash
cd frontend
npm run build       # Creates dist/ folder

cd ../backend
# Use gunicorn instead of Flask dev server
pip install gunicorn
gunicorn -b 0.0.0.0:5000 -w 4 run:app
```

---

## Troubleshooting

### CORS Error
**Solution**: Check that CORS_ORIGINS in backend .env includes your frontend URL
```bash
# Development:
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Production:
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

### Port Already in Use
**Solution**: Kill the process or use a different port
```bash
# Find what's using port 5000
lsof -i :5000

# Or start on different port
FLASK_PORT=5001 python run.py
```

### Modules Not Found
**Solution**: Ensure virtual environments are activated
```bash
# Backend
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Frontend
npm install --legacy-peer-deps
```

---

## Important Notes

### 🔑 Security Best Practices
- ✅ Console.logs removed for production
- ✅ API endpoints configured via environment variables
- ✅ Secret keys must be changed in production
- ⚠️ Do NOT commit .env files to Git
- ⚠️ Always use HTTPS in production
- ⚠️ Use httpOnly cookies for token storage (not localStorage)

### 📦 Dependencies Updated
- Added: `i18next` & `react-i18next`
- Frontend package.json updated automatically

### 🚀 Performance
- Code splitting ready
- Lazy loading components ready
- Image optimization recommendations included
- Database indexes recommended

---

## Next Steps

1. **Read Security Guide**: `SECURITY_AND_PRODUCTION_GUIDE.md`
2. **Review Production Optimization**: `PRODUCTION_OPTIMIZATION_GUIDE.md`
3. **Setup Local Debugging**: `LOCALHOST_DEBUG_GUIDE.md`
4. **Generate Production Keys**: Follow security guide
5. **Test in Staging**: Before production deployment

---

## Support & Documentation

### Guides Available
- 📖 `LOCALHOST_DEBUG_GUIDE.md` - Local development & debugging
- 🔒 `SECURITY_AND_PRODUCTION_GUIDE.md` - Security checklist
- ⚡ `PRODUCTION_OPTIMIZATION_GUIDE.md` - Performance & deployment
- 📋 `README.md` - Original project overview

### Common Commands

**Backend**
```bash
flask db upgrade        # Apply migrations
flask shell            # Interactive Python shell
pytest                 # Run tests
```

**Frontend**
```bash
npm run dev            # Development server
npm run build          # Production build
npm run lint           # Code linting
```

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│            Healing Herbs Application                │
├──────────────────┬──────────────────────────────────┤
│                  │                                  │
│    Frontend      │          Backend                 │
│  (React/Vite)    │      (Flask/Python)             │
│                  │                                  │
├──────────────────┼──────────────────────────────────┤
│ • i18n (AR/EN)   │ • JWT Authentication           │
│ • Language       │ • CORS + Rate Limiting          │
│   Switcher       │ • Recipe Management             │
│ • Auth Modal     │ • Q&A System                    │
│ • Guest          │ • Medical Tests                 │
│   Restrictions   │ • AI Chat Integration           │
│ • Env Config     │ • Email Notifications           │
│                  │                                 │
└──────────────────┴──────────────────────────────────┘
           │                         │
           └────────────────────────┘
                API/REST
                (http/https)
```

---

## Performance Metrics (Expected)

- **Frontend**: ~50KB gzipped (after optimization)
- **Backend**: ~200ms avg response time
- **Database**: SQLite (dev) / PostgreSQL (prod)
- **Cache**: Redis ready
- **Rate Limit**: 200 requests/day, 50 requests/hour

---

## Version Information

- **Frontend**: React 19.1.1 + Vite 7.1.2
- **Backend**: Flask + SQLAlchemy
- **Python**: 3.11+
- **Node.js**: 18+
- **i18n**: i18next 23.7.6

---

Created: May 2025
Last Updated: May 25, 2026

