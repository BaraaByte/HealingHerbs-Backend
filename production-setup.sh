#!/bin/bash

# Production Deployment Setup Script
# Run this script before deploying to production

set -e  # Exit on error

echo "🚀 Healing Herbs - Production Deployment Setup"
echo "=============================================="

# Check for .env file
if [ ! -f ".env" ]; then
    echo "❌ .env file not found!"
    echo "Creating .env from .env.production..."
    cp .env.production .env
    echo "⚠️  Please edit .env with your production values!"
    exit 1
fi

# Generate secure keys if not present
if ! grep -q "JWT_SECRET_KEY=" .env || grep "JWT_SECRET_KEY=jwt-secret" .env; then
    echo "🔑 Generating new JWT_SECRET_KEY..."
    NEW_JWT_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
    sed -i "s/JWT_SECRET_KEY=.*/JWT_SECRET_KEY=$NEW_JWT_KEY/" .env
    echo "✅ JWT_SECRET_KEY updated"
fi

if ! grep -q "SECRET_KEY=" .env || grep "SECRET_KEY=dev-key" .env; then
    echo "🔑 Generating new SECRET_KEY..."
    NEW_SECRET=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
    sed -i "s/SECRET_KEY=.*/SECRET_KEY=$NEW_SECRET/" .env
    echo "✅ SECRET_KEY updated"
fi

# Check database
echo ""
echo "📦 Checking database..."
if [ "$DATABASE_URL" == "sqlite:///app.db" ]; then
    echo "⚠️  WARNING: Using SQLite in production!"
    echo "   Recommended: PostgreSQL or MySQL"
fi

# Check rate limiting
if [ "$RATE_LIMIT_STORAGE_URL" == "memory://" ]; then
    echo "⚠️  WARNING: Rate limiting using memory storage!"
    echo "   Recommended: Redis for production"
fi

# Check CORS
if grep -q "CORS_ORIGINS=http://localhost" .env; then
    echo "⚠️  WARNING: CORS still configured for localhost!"
    echo "   Update CORS_ORIGINS in .env"
fi

echo ""
echo "✅ Production setup validation complete!"
echo ""
echo "Next steps:"
echo "1. Verify all settings in .env"
echo "2. Set up database: flask db upgrade"
echo "3. Run tests: pytest"
echo "4. Start server: python run.py"

