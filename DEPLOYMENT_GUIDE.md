# DEPLOYMENT GUIDE

## Healing Herbs - Production Deployment

### Prerequisites
- Python 3.8+
- PostgreSQL 12+
- Nginx or Apache
- Ubuntu/Debian server
- Domain name and SSL certificate

---

## Phase 1: Server Setup

### 1. Create User and Update System
```bash
# Create dedicated user
sudo useradd -m -s /bin/bash healingherbsapp
sudo su - healingherbsapp

# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y python3-pip python3-venv postgresql postgresql-contrib nginx git curl
```

### 2. Setup PostgreSQL
```bash
# Login to PostgreSQL
sudo -u postgres psql

# Create database and user
CREATE DATABASE healing_herbs;
CREATE USER healing_herbs_user WITH PASSWORD 'secure_password';
ALTER ROLE healing_herbs_user SET client_encoding TO 'utf8';
ALTER ROLE healing_herbs_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE healing_herbs_user SET default_transaction_deferrable TO on;
ALTER ROLE healing_herbs_user SET default_transaction_deferrable TO on;
GRANT ALL PRIVILEGES ON DATABASE healing_herbs TO healing_herbs_user;
\q
```

---

## Phase 2: Flask Application Setup

### 1. Clone Repository
```bash
cd /home/healingherbsapp
git clone <your-repo-url> healing-herbs
cd healing-herbs/backend-flask
```

### 2. Setup Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate

pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

### 3. Configure Environment
```bash
# Copy environment template
cp .env.example .env

# Edit configuration
nano .env
```

**Production .env example:**
```env
FLASK_ENV=production
SECRET_KEY=your-super-secure-random-key-here

DATABASE_URL=postgresql://healing_herbs_user:secure_password@localhost/healing_herbs
SQLALCHEMY_TRACK_MODIFICATIONS=False

JWT_SECRET_KEY=your-jwt-secret-key
JWT_ACCESS_TOKEN_EXPIRES=900
JWT_REFRESH_TOKEN_EXPIRES=2592000

MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-specific-password

OPENROUTER_API_KEY=your-api-key

CORS_ORIGINS=https://your-frontend-domain.com

DEBUG=False
```

### 4. Initialize Database
```bash
python -c "from app import create_app, db; app = create_app('production'); db.create_all()"
```

---

## Phase 3: Gunicorn Setup

### 1. Install Gunicorn
```bash
pip install gunicorn
```

### 2. Create Systemd Service
```bash
sudo nano /etc/systemd/system/healing-herbs.service
```

Add:
```ini
[Unit]
Description=Healing Herbs Flask API
After=network.target

[Service]
Type=notify
User=healingherbsapp
WorkingDirectory=/home/healingherbsapp/healing-herbs/backend-flask
Environment="PATH=/home/healingherbsapp/healing-herbs/backend-flask/venv/bin"
ExecStart=/home/healingherbsapp/healing-herbs/backend-flask/venv/bin/gunicorn \
    --workers 4 \
    --worker-class sync \
    --bind 127.0.0.1:5000 \
    --timeout 120 \
    --access-logfile /var/log/healing-herbs/access.log \
    --error-logfile /var/log/healing-herbs/error.log \
    "app:create_app('production')"

[Install]
WantedBy=multi-user.target
```

### 3. Create Log Directory
```bash
sudo mkdir -p /var/log/healing-herbs
sudo chown healingherbsapp:healingherbsapp /var/log/healing-herbs
```

### 4. Enable and Start Service
```bash
sudo systemctl daemon-reload
sudo systemctl enable healing-herbs
sudo systemctl start healing-herbs
sudo systemctl status healing-herbs
```

---

## Phase 4: Nginx Reverse Proxy

### 1. Create Nginx Configuration
```bash
sudo nano /etc/nginx/sites-available/healing-herbs
```

Add:
```nginx
upstream healing_herbs_app {
    server 127.0.0.1:5000;
}

server {
    listen 80;
    server_name api.your-domain.com;

    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.your-domain.com;

    ssl_certificate /path/to/ssl/certificate.crt;
    ssl_certificate_key /path/to/ssl/private.key;

    # SSL Configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    client_max_body_size 20M;

    location / {
        proxy_pass http://healing_herbs_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # WebSocket support (if needed)
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";

        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # Gzip compression
    gzip on;
    gzip_types text/plain text/css application/json application/javascript;
    gzip_min_length 1000;
}
```

### 2. Enable Configuration
```bash
sudo ln -s /etc/nginx/sites-available/healing-herbs /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## Phase 5: SSL Certificate (Let's Encrypt)

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot certonly --nginx -d api.your-domain.com
```

Update Nginx config with certificate paths, then:
```bash
sudo systemctl restart nginx
```

---

## Phase 6: Frontend Deployment

### 1. Build Frontend
```bash
cd /home/healingherbsapp/healing-herbs/frontend
npm install
npm run build
```

### 2. Deploy with GitHub Pages or Custom Server
**Option A: GitHub Pages (recommended)**
```bash
npm run deploy
```

**Option B: Custom Server**
```bash
# Copy dist folder to web server
scp -r dist/ user@your-domain.com:/var/www/healing-herbs/

# Configure Nginx for frontend
```

---

## Phase 7: Monitoring and Maintenance

### 1. Check Service Status
```bash
sudo systemctl status healing-herbs
sudo journalctl -u healing-herbs -f  # View logs
```

### 2. Database Backup
```bash
# Daily backup
sudo -u postgres pg_dump healing_herbs > /backups/healing_herbs_$(date +%Y%m%d).sql

# Add to crontab for automatic backups
0 2 * * * sudo -u postgres pg_dump healing_herbs > /backups/healing_herbs_$(date +\%Y\%m\%d).sql
```

### 3. Log Rotation
```bash
sudo nano /etc/logrotate.d/healing-herbs
```

Add:
```
/var/log/healing-herbs/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 healingherbsapp healingherbsapp
    sharedscripts
}
```

### 4. Monitoring Tools
- **PM2**: For process management
- **Sentry**: For error tracking
- **DataDog/New Relic**: For APM
- **Prometheus**: For metrics

---

## Troubleshooting

### Service won't start
```bash
# Check logs
journalctl -u healing-herbs -n 50

# Check database connection
sudo -u healingherbsapp python -c "import psycopg2; psycopg2.connect('dbname=healing_herbs user=healing_herbs_user password=xxx')"
```

### High Memory/CPU
```bash
# Restart service
sudo systemctl restart healing-herbs

# Adjust worker count in systemd service
# Reduce --workers value
```

### Database Issues
```bash
# Connect to database
sudo -u postgres psql healing_herbs

# Check space
\d  # List tables
SELECT pg_size_pretty(pg_database_size('healing_herbs'));
```

---

## Performance Optimization

### 1. Database
- Add indexes on frequently queried columns
- Regular VACUUM and ANALYZE
- Connection pooling with pgBouncer

### 2. Application
- Enable response caching
- Use CDN for static files
- Optimize database queries
- Implement rate limiting

### 3. Infrastructure
- Load balancing with multiple instances
- Redis caching layer
- Static file CDN (CloudFront, Cloudflare)

---

## Automatic Updates

```bash
sudo nano /etc/apt/apt.conf.d/50unattended-upgrades

# Enable unattended upgrades for security patches
```

---

## Monitoring Dashboard

Create a simple status page:
- Response time metrics
- Error rate
- Database health
- Uptime percentage

Use tools like: Uptime Robot, StatusPage.io, or Grafana

---

## Backup and Recovery

### Daily Backups
```bash
# Create backup script
sudo nano /usr/local/bin/backup-healing-herbs.sh
```

Add:
```bash
#!/bin/bash
BACKUP_DIR="/backups/healing-herbs"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# Database backup
sudo -u postgres pg_dump healing_herbs | gzip > $BACKUP_DIR/db_$DATE.sql.gz

# Application backup
tar -czf $BACKUP_DIR/app_$DATE.tar.gz /home/healingherbsapp/healing-herbs

# Keep only 30 days of backups
find $BACKUP_DIR -mtime +30 -delete
```

Make executable and add to crontab:
```bash
chmod +x /usr/local/bin/backup-healing-herbs.sh
0 3 * * * /usr/local/bin/backup-healing-herbs.sh
```

---

## Scaling Considerations

For larger deployments:
1. Multiple Flask instances behind load balancer
2. Separate read/write databases
3. Caching layer (Redis)
4. Message queue (Celery + RabbitMQ)
5. Microservices architecture
6. Kubernetes container orchestration

---

## Support

For issues, check:
1. Service logs: `journalctl -u healing-herbs`
2. Nginx logs: `/var/log/nginx/`
3. Database logs: `/var/log/postgresql/`
4. Application error tracking: Sentry
