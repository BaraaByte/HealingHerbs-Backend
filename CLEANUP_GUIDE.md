# FILES TO REMOVE OR ARCHIVE

## Django Backend (d:\Healing-Herbs\backend\) - Deprecated

Since we've migrated to Flask, the following Django files can be removed:

### Core Django Files
- `manage.py` - Django management script (no longer needed)
- `Codix/settings.py` - Django settings (use Flask config.py instead)
- `Codix/asgi.py` - ASGI configuration (Flask doesn't use this)
- `Codix/wsgi.py` - WSGI configuration (use gunicorn instead)
- `Codix/urls.py` - Django URL routing (use Flask blueprints instead)

### Application Directories (can be removed)
```
backend/
├── appointments/        # ❌ Remove - migrated to Flask
├── authentication/      # ❌ Remove - migrated to Flask
├── community/          # ❌ Remove - migrated to Flask
├── core/              # ❌ Remove - migrated to Flask
├── herbs/             # ❌ Remove - migrated to Flask
├── website/           # ❌ Remove - migrated to Flask
├── staticfiles/       # ⚠️ Keep temporarily for reference
├── t.py              # ❌ Remove - test file
├── UploadToGitHub.py # ❌ Remove - utility script
└── startServer.py    # ❌ Remove - use Flask instead
```

### Django-Specific Files to Remove
- `*/migrations/` - Django migrations (Flask uses Alembic instead)
- `*/tests.py` - Django tests (recreate in Flask if needed)
- `*/admin.py` - Django admin (not needed, use admin dashboard if desired)
- `*/apps.py` - Django app configurations
- `*/__init__.py` - Django app init files

---

## What to Keep

### Keep for Reference
- `backend/API_DOCS.html` - API documentation (update with Flask endpoints)
- `backend/server.txt` - Server notes (archive)
- Old migrations for historical reference (in `ARCHIVED` folder)

### Archive Strategy
```
backend_ARCHIVED/           # Create this folder
├── Original Django Code/
│   ├── appointments/
│   ├── authentication/
│   ├── community/
│   └── ...
├── migrations_history/
└── README_ARCHIVED.md
```

---

## Cleanup Commands

### Remove unused files (after backup)
```bash
cd d:\Healing-Herbs\backend

# Remove Django apps
rmdir /S /Q appointments
rmdir /S /Q authentication
rmdir /S /Q community
rmdir /S /Q core
rmdir /S /Q herbs
rmdir /S /Q website

# Remove Django files
del manage.py
del t.py
del UploadToGitHub.py
del startServer.py

# Clean Codix folder
del Codix\settings.py
del Codix\asgi.py
del Codix\wsgi.py
del Codix\urls.py
del Codix\__pycache__\*.*
```

### Archive old code
```bash
# Create archive folder
mkdir backend_ARCHIVED

# Move Django apps
move appointments backend_ARCHIVED\
move authentication backend_ARCHIVED\
move community backend_ARCHIVED\
move core backend_ARCHIVED\
move herbs backend_ARCHIVED\
move website backend_ARCHIVED\
```

---

## Unused Frontend Files

### Files to Optimize/Remove

Potential unused components in `frontend/src/components/`:
- Check for dead code references
- Remove commented-out code
- Consolidate similar components
- Use tree-shaking with proper imports

### Frontend Optimization
1. Run bundle analyzer
   ```bash
   npm install --save-dev vite-plugin-visualizer
   ```

2. Check for unused CSS
   ```bash
   npm install --save-dev purgecss
   ```

3. Identify unused components
   ```bash
   # Use VS Code: Edit → Find → Find All References
   ```

---

## Unused Dependencies

### Django Backend
Remove from `pip freeze`:
- django (all Django packages)
- djangorestframework
- django-cors-headers
- djangorestframework-simplejwt
- psycopg2
- python-dotenv
- requests
- cryptography

### Frontend
Audit with:
```bash
npm audit
npm outdated
npm ls --depth=0
```

Remove unused packages:
```bash
npm uninstall <package-name>
```

---

## Database

### Action Required
1. **Backup** existing Django database
   ```bash
   python manage.py dumpdata > django_backup.json
   ```

2. **Keep as archive** in S3 or backup folder
3. **Migrate data** using `migrate_data.py`
4. **Verify** all data is correctly migrated
5. **Delete** old Django database when confirmed

---

## Documentation

### To Remove/Archive
- `backend/API_DOCS.html` - Replace with Flask API docs
- Old setup guides
- Django-specific README files

### To Update
- Main README.md - Point to Flask backend
- Architecture documentation
- Deployment guide

### To Create
- ✅ Flask API documentation (done)
- ✅ Deployment guide (done)
- ✅ Migration guide (done)

---

## Final Cleanup Checklist

- [ ] Backup entire Django backend folder
- [ ] Backup Django database
- [ ] Test Flask app completely
- [ ] Migrate all data to Flask
- [ ] Update frontend .env to point to Flask API
- [ ] Test frontend with Flask API
- [ ] Remove unused Django files
- [ ] Archive old Django code
- [ ] Delete old database (after 30-day safety period)
- [ ] Update all documentation
- [ ] Update deployment process
- [ ] Test production deployment
- [ ] Set up monitoring

---

## File Size Estimation

### Django Backend (to be removed)
```
~150-200 MB (including node_modules equivalent)
```

### Flask Backend (new, optimized)
```
~50-75 MB (much smaller and faster)
```

**Estimated storage savings: 50-60% reduction**

---

## References

- Flask Migration Guide: `FLASK_MIGRATION_GUIDE.md`
- Deployment Guide: `DEPLOYMENT_GUIDE.md`
- Frontend Optimization: `FRONTEND_OPTIMIZATION.md`
