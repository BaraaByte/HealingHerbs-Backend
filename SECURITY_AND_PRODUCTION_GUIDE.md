# 🔒 Security & Production Readiness Checklist

## Backend Security Fixes

### 1. Environment Variables Setup
Before deploying to production, you MUST:

```bash
# Generate secure random keys
python -c "import secrets; print('JWT_SECRET_KEY=' + secrets.token_urlsafe(32))"
python -c "import secrets; print('SECRET_KEY=' + secrets.token_urlsafe(32))"
```

Add to your `.env` file:
```env
# MUST CHANGE THESE IN PRODUCTION
JWT_SECRET_KEY=<generate-random-string>
SECRET_KEY=<generate-random-string>

# Other critical settings
FLASK_ENV=production
DEBUG=false
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

### 2. Token Security Best Practices
- ✅ Access tokens expire in 3600 seconds (1 hour) - GOOD
- ✅ Refresh tokens expire in 2592000 seconds (30 days) - GOOD
- ⚠️ Refresh tokens should be stored in httpOnly cookies (not localStorage)
- ⚠️ Consider implementing token rotation

### 3. HTTPS & SSL
- Production should use HTTPS only
- Set up SSL certificate (Let's Encrypt free option)
- Enable HSTS header for at least 1 year

### 4. Database Security
- Use PostgreSQL in production (not SQLite)
- Enable SSL for database connections
- Regular backups with encryption
- Principle of least privilege for DB user

### 5. Rate Limiting
- Currently using placeholder memory storage
- **FOR PRODUCTION**: Implement Redis-based rate limiting
- Install: `pip install redis`
- Set `RATE_LIMIT_STORAGE_URL=redis://localhost:6379`

### 6. CORS Configuration
- Current: Hardcoded to origin
- **CHECK**: Update `CORS_ORIGINS` in .env to match your domain
- Never use wildcard (*) in production

### 7. Input Validation
- All endpoints validate input using Pydantic
- SQL injection protection: Using SQLAlchemy ORM
- XSS protection: JSON responses auto-escaped

### 8. API Key Protection
- Gemini API Key: Must be kept secret (never in frontend)
- Store sensitive keys in environment variables only
- Rotate keys periodically

---

## Frontend Security Fixes

### 1. Token Storage (⚠️ CRITICAL)
**Current**: Tokens stored in localStorage (vulnerable to XSS)
**Recommendation for Production**:
```javascript
// Use httpOnly cookies instead
document.cookie = `access_token=${token}; httpOnly; Secure; SameSite=Strict; max-age=3600`;
```

### 2. Environment Configuration
✅ Done: Added `.env.production` and `.env.development`
- Never commit `.env` files to Git
- Add `.env*` to `.gitignore`

### 3. API Endpoint Security
✅ Done: Updated axiosInstance to use environment variables
- Verify `VITE_API_BASE_URL` matches your backend URL
- Use HTTPS in production

### 4. CSP Headers (Backend)
Should be configured in Flask backend:
```python
@app.after_request
def set_security_headers(response):
    response.headers['Content-Security-Policy'] = "default-src 'self'"
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    return response
```

### 5. Remove Sensitive Data
✅ Done: All console.logs removed
- Ensure no API keys in frontend code
- No sensitive information in error messages

### 6. Build Optimization
```bash
npm run build  # Creates optimized production build
```
- Minifies and bundles code
- Tree-shakes unused code
- Generates source maps securely

---

## Production Deployment Checklist

- [ ] Generate new JWT_SECRET_KEY and SECRET_KEY
- [ ] Set FLASK_ENV=production
- [ ] Verify CORS_ORIGINS matches your domain
- [ ] Set up Redis for rate limiting
- [ ] Enable HTTPS/SSL
- [ ] Configure database for production (PostgreSQL)
- [ ] Set up automated backups
- [ ] Enable monitoring and logging
- [ ] Test all API endpoints
- [ ] Run security audit: `npm audit` (frontend)
- [ ] Update dependencies to latest secure versions
- [ ] Configure CDN for static assets
- [ ] Set up error tracking (Sentry)
- [ ] Enable rate limiting on all endpoints
- [ ] Configure HSTS header
- [ ] Set up WAF (Web Application Firewall)

---

## Environment Variable Reference

See `.env.example` for all available configuration options.

### Critical for Production:
- `FLASK_ENV` = production
- `DEBUG` = false
- `JWT_SECRET_KEY` = [random-secret]
- `SECRET_KEY` = [random-secret]
- `DATABASE_URL` = postgresql://user:pass@host/db
- `RATE_LIMIT_STORAGE_URL` = redis://localhost:6379
- `CORS_ORIGINS` = your-domain.com

---

## Monitoring & Logging

### Recommended Tools:
- **Error Tracking**: Sentry (free tier available)
- **Monitoring**: Prometheus + Grafana
- **Logging**: ELK Stack or Datadog
- **Security**: OWASP ZAP for vulnerability scanning

---

## Regular Maintenance

- Update dependencies monthly: `npm outdated`, `pip list --outdated`
- Run security audit quarterly: `npm audit`, `safety check`
- Review access logs monthly
- Rotate secrets every 90 days
- Test disaster recovery monthly

