# Healing Herbs - Production Optimization Guide

## Performance Optimization

### Frontend

#### 1. Bundle Size Reduction
- Implement code splitting for routes
- Lazy load components: `React.lazy()` with `<Suspense>`
- Use dynamic imports for heavy libraries
- Remove unused dependencies

#### 2. Image Optimization
- Use WebP format where possible
- Serve responsive images with srcset
- Implement lazy loading for below-the-fold images
- Use CDN for static assets

#### 3. Caching Strategy
```javascript
// Service Worker for offline support
// Cache API responses with stale-while-revalidate strategy
```

#### 4. Minification & Compression
- ✅ Vite already minifies in production build
- Enable gzip/brotli compression on web server
- Minify CSS and JS

#### 5. Font Optimization
- Load only necessary font weights
- Use `font-display: swap` for better performance
- Consider system fonts as fallback

### Backend

#### 1. Database Optimization
- Add indexes on frequently queried fields
- Use pagination for large result sets
- Implement query caching
- Connection pooling (already configured)

#### 2. API Response Optimization
- Implement response compression (gzip)
- Use pagination: `?page=1&limit=20`
- Only return necessary fields
- Implement field filtering

#### 3. Rate Limiting & Caching
- Cache successful responses
- Implement ETags for conditional requests
- Use Redis for session and cache storage

#### 4. Server Configuration
- Use production WSGI server: Gunicorn
- Enable HTTP/2
- Configure keep-alive connections
- Tune connection timeouts

---

## Deployment Configuration

### Docker Setup

```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["gunicorn", "-b", "0.0.0.0:5000", "-w", "4", "run:app"]
```

### Docker Compose

```yaml
version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - DATABASE_URL=postgresql://user:password@postgres:5432/healing_herbs
    depends_on:
      - postgres
      - redis

  frontend:
    build: ./frontend
    ports:
      - "3000:80"
    environment:
      - VITE_API_BASE_URL=http://backend:5000

  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: healing_herbs
      POSTGRES_PASSWORD: secure_password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  postgres_data:
```

### Nginx Configuration

```nginx
server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Frontend
    location / {
        root /var/www/healing-herbs/frontend/dist;
        try_files $uri $uri/ /index.html;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # API proxy
    location /api/ {
        proxy_pass http://backend:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}

server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}
```

---

## Monitoring & Logging

### Key Metrics to Monitor
- Response time (p50, p95, p99)
- Error rate
- Database query performance
- Cache hit ratio
- Memory usage
- CPU usage
- Disk I/O

### Logging Best Practices
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
```

### Error Tracking
- Integrate Sentry for error tracking
- Set up alerts for critical errors
- Regular log analysis

---

## Testing Before Production

### Backend Tests
```bash
pytest --cov=app tests/
```

### Frontend Tests
```bash
npm run test
npm run test:e2e  # if configured
```

### Load Testing
```bash
# Using Apache Bench
ab -n 1000 -c 10 https://yourdomain.com/

# Using Locust for more complex scenarios
locust -f locustfile.py --host=https://yourdomain.com
```

---

## Rollback Strategy

1. Keep previous version tags in Docker registry
2. Use blue-green deployment strategy
3. Have database migration rollback plan
4. Monitor for errors post-deployment
5. Be ready to revert within 15 minutes

---

## Cost Optimization

### Hosting Options
- **Small Scale**: Heroku, Railway, Render
- **Medium Scale**: DigitalOcean, Linode
- **Large Scale**: AWS, GCP, Azure

### Database
- PostgreSQL (managed): Amazon RDS, DigitalOcean
- Redis Cache: Redis Cloud
- Storage: S3-compatible services

### CDN
- Cloudflare (free tier available)
- Amazon CloudFront
- BunnyCDN

