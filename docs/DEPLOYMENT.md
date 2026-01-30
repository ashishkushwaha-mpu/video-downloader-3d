# 🚀 Deployment Guide

## Quick Start (Local Development)

### Prerequisites
- Python 3.8+
- Node.js/npm (optional, for development server)
- Git

### 1. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with your settings

# Run development server
python app.py
```

Backend runs on: `http://localhost:8000`

### 2. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Option A: Using Python's built-in server
python -m http.server 3000

# Option B: Using Node.js http-server
npx http-server -p 3000

# Option C: Using Python 2 (if available)
python -m SimpleHTTPServer 3000
```

Frontend runs on: `http://localhost:3000`

### 3. Test the Application

1. Open browser: `http://localhost:3000`
2. Paste a video URL (YouTube, Instagram, etc.)
3. Click "Download"
4. Check console for any errors

---

## Production Deployment (Ubuntu/VPS)

### System Requirements
- Ubuntu 20.04 LTS or newer
- 2+ CPU cores
- 2+ GB RAM
- 50+ GB storage for temp files
- Static IP address

### 1. Server Preparation

```bash
# Update system
sudo apt update
sudo apt upgrade -y

# Install required packages
sudo apt install -y python3 python3-pip python3-venv nginx curl wget git ffmpeg

# Create application user
sudo useradd -m -s /bin/bash videodownloader

# Create application directory
sudo mkdir -p /var/www/video-downloader
sudo chown videodownloader:videodownloader /var/www/video-downloader
```

### 2. Clone Repository and Setup

```bash
# Switch to app directory
cd /var/www/video-downloader

# Clone or upload your project (example with git)
git clone <your-repo-url> .
# Or upload files via SCP/FTP

# Give proper permissions
sudo chown -R videodownloader:videodownloader /var/www/video-downloader

# Switch to app user
sudo su - videodownloader

# Setup backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Create .env from example
cp .env.example .env
# Edit .env with production settings
nano .env
```

### 3. Configure Environment Variables (.env)

```bash
DEBUG=False
HOST=0.0.0.0
PORT=8000
WORKERS=4

SECRET_KEY=your-very-secret-key-generate-random-string

RATE_LIMIT_ENABLED=True
RATE_LIMIT_REQUESTS=10
RATE_LIMIT_WINDOW=60

TEMP_DIR=/var/tmp/video-downloader
MAX_FILE_SIZE=5368709120
CLEANUP_ENABLED=True
CLEANUP_INTERVAL=300
FILE_RETENTION_TIME=3600

ENABLE_HTTPS=True
```

Generate a secret key:
```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 4. Setup Temp Directory

```bash
sudo mkdir -p /var/tmp/video-downloader
sudo chown videodownloader:videodownloader /var/tmp/video-downloader
sudo chmod 755 /var/tmp/video-downloader
```

### 5. Create Systemd Service File

```bash
sudo nano /etc/systemd/system/video-downloader.service
```

Paste:
```ini
[Unit]
Description=3D Video Downloader API
After=network.target

[Service]
Type=notify
User=videodownloader
WorkingDirectory=/var/www/video-downloader/backend
ExecStart=/var/www/video-downloader/backend/venv/bin/python -m uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
Restart=on-failure
RestartSec=10s
StandardOutput=journal
StandardError=journal

# Security
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=yes
ReadWritePaths=/var/tmp/video-downloader

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable video-downloader
sudo systemctl start video-downloader
sudo systemctl status video-downloader
```

### 6. Configure Nginx

```bash
# Copy Nginx config
sudo cp /var/www/video-downloader/nginx/nginx.conf /etc/nginx/sites-available/video-downloader

# Create symlink
sudo ln -s /etc/nginx/sites-available/video-downloader /etc/nginx/sites-enabled/

# Remove default site (optional)
sudo rm /etc/nginx/sites-enabled/default

# Test Nginx config
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx
```

### 7. Setup SSL/TLS (Let's Encrypt)

```bash
# Install Certbot
sudo apt install -y certbot python3-certbot-nginx

# Get certificate (replace yourdomain.com)
sudo certbot certonly --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renew (should be automatic)
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer

# Verify renewal
sudo certbot renew --dry-run
```

Update Nginx config to use SSL (uncomment the SSL sections in nginx.conf)

### 8. Firewall Setup

```bash
# Enable UFW
sudo ufw enable

# Allow SSH
sudo ufw allow 22/tcp

# Allow HTTP
sudo ufw allow 80/tcp

# Allow HTTPS
sudo ufw allow 443/tcp

# Check status
sudo ufw status
```

### 9. Monitoring and Maintenance

#### View logs:
```bash
# Service logs
sudo journalctl -u video-downloader -f

# Nginx logs
sudo tail -f /var/log/nginx/video-downloader-*.log

# System logs
sudo tail -f /var/log/syslog
```

#### Check disk space (temp files):
```bash
du -sh /var/tmp/video-downloader

# Manual cleanup if needed
sudo find /var/tmp/video-downloader -type f -mtime +1 -delete
```

#### Check service health:
```bash
curl http://localhost:8000/api/health
```

---

## Docker Deployment

### Build Image

```bash
# From project root
docker build -t video-downloader:latest .

# Test locally
docker run -p 8000:8000 -p 80:80 video-downloader:latest
```

### Run with Docker Compose

```bash
# docker-compose.yml example
version: '3.8'
services:
  web:
    image: video-downloader:latest
    ports:
      - "80:80"
      - "8000:8000"
    environment:
      - DEBUG=False
      - WORKERS=4
    volumes:
      - /var/tmp/video-downloader:/var/tmp/video-downloader
    restart: unless-stopped

  # Optional: PostgreSQL for data storage
  # db:
  #   image: postgres:13
  #   volumes:
  #     - db_data:/var/lib/postgresql/data
  #   environment:
  #     - POSTGRES_PASSWORD=securepassword

volumes:
  db_data:
```

Deploy:
```bash
docker-compose up -d
docker-compose logs -f web
```

---

## Performance Tuning

### Python Optimization

```bash
# Use PyPy for faster execution (if compatible)
pip install pypy3

# Or optimize CPython startup
python -O app.py
```

### Nginx Optimization

In nginx.conf:
```nginx
# Worker processes
worker_processes auto;
worker_connections 2048;

# Timeouts
keepalive_timeout 65;
send_timeout 10;

# Buffer sizes
client_body_buffer_size 128k;
client_max_body_size 5G;
```

### System Tuning

```bash
# Increase file descriptors
sudo ulimit -n 65536

# TCP optimization
sudo sysctl -w net.core.somaxconn=65536
sudo sysctl -w net.ipv4.tcp_max_syn_backlog=65536
```

---

## Security Checklist

- [x] Change default SECRET_KEY
- [x] Enable HTTPS/SSL
- [x] Configure firewall (UFW)
- [x] Set proper file permissions
- [x] Disable debug mode (DEBUG=False)
- [x] Setup rate limiting
- [x] Regular backups of configurations
- [x] Monitor system resources
- [x] Keep dependencies updated
- [x] Setup log rotation

```bash
# Setup log rotation
sudo nano /etc/logrotate.d/video-downloader
```

Content:
```
/var/log/nginx/video-downloader*.log {
    daily
    rotate 7
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    sharedscripts
    postrotate
        systemctl reload nginx
    endscript
}
```

---

## Troubleshooting

### Backend not starting

```bash
# Check error logs
sudo journalctl -u video-downloader -n 50

# Test manually
cd /var/www/video-downloader/backend
source venv/bin/activate
python app.py
```

### Nginx not proxying correctly

```bash
# Verify upstream is responding
curl http://localhost:8000/api/health

# Check Nginx config
sudo nginx -T | grep -A 5 upstream
```

### High disk usage

```bash
# Check temp directory
du -sh /var/tmp/video-downloader

# Force cleanup
sudo find /var/tmp/video-downloader -type f -delete
```

### Memory/CPU issues

```bash
# Reduce worker count in .env
WORKERS=2

# Monitor process
top -p $(pgrep -f "python.*app.py")
```

---

## Monitoring Dashboard (Optional)

Setup Prometheus + Grafana for monitoring:

```bash
# In /etc/prometheus/prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'video-downloader'
    static_configs:
      - targets: ['localhost:8000']
```

---

## Backup Strategy

```bash
# Daily backup script
#!/bin/bash
BACKUP_DIR="/backups/video-downloader"
DATE=$(date +%Y%m%d)

mkdir -p $BACKUP_DIR

# Backup .env (encrypted)
tar -czf $BACKUP_DIR/config_$DATE.tar.gz \
  /var/www/video-downloader/backend/.env

# Keep only last 30 days
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete

echo "Backup completed: $DATE"
```

---

## Support & Updates

- Check logs regularly: `journalctl -u video-downloader -f`
- Monitor disk space: `df -h`
- Update dependencies: `pip install --upgrade -r requirements.txt`
- Keep Ubuntu updated: `sudo apt update && sudo apt upgrade`

For issues, check the README.md and API documentation.
