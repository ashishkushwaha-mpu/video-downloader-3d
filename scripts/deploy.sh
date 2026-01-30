#!/bin/bash

# 3D Video Downloader - Production Deployment Script
# Run this on a fresh Ubuntu 20.04 LTS VPS

set -e

echo "🚀 3D Video Downloader - Production Deployment"
echo "=============================================="
echo ""

# Check if running as root for initial setup
if [ "$EUID" -ne 0 ]; then 
    echo "❌ This script must be run as root for initial setup"
    echo "Run: sudo bash scripts/deploy.sh"
    exit 1
fi

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Configuration
APP_USER="videodownloader"
APP_DIR="/var/www/video-downloader"
TEMP_DIR="/var/tmp/video-downloader"

echo "📋 Starting deployment..."
echo "App Directory: $APP_DIR"
echo "App User: $APP_USER"
echo ""

# Step 1: Update system
echo "📦 Step 1: Updating system packages..."
apt update > /dev/null 2>&1
apt upgrade -y > /dev/null 2>&1
echo -e "${GREEN}✓ System packages updated${NC}"

# Step 2: Install dependencies
echo "📦 Step 2: Installing dependencies..."
apt install -y python3 python3-pip python3-venv nginx curl wget git ffmpeg > /dev/null 2>&1
echo -e "${GREEN}✓ Dependencies installed${NC}"

# Step 3: Create app user
echo "👤 Step 3: Creating application user..."
if ! id "$APP_USER" &>/dev/null; then
    useradd -m -s /bin/bash "$APP_USER"
    echo -e "${GREEN}✓ User '$APP_USER' created${NC}"
else
    echo -e "${YELLOW}→ User '$APP_USER' already exists${NC}"
fi

# Step 4: Create directories
echo "📁 Step 4: Creating application directories..."
mkdir -p "$APP_DIR"
mkdir -p "$TEMP_DIR"
chown -R "$APP_USER:$APP_USER" "$APP_DIR" "$TEMP_DIR"
chmod 755 "$TEMP_DIR"
echo -e "${GREEN}✓ Directories created${NC}"

# Step 5: Clone/copy application
echo "📥 Step 5: Preparing application files..."
if [ ! -f "$APP_DIR/backend/app.py" ]; then
    echo "Please upload/clone your application to $APP_DIR"
    echo "Then run: sudo bash scripts/deploy.sh"
    exit 1
fi

chown -R "$APP_USER:$APP_USER" "$APP_DIR"
echo -e "${GREEN}✓ Application files ready${NC}"

# Step 6: Setup Python environment
echo "🐍 Step 6: Setting up Python environment..."
cd "$APP_DIR/backend"

if [ ! -d "venv" ]; then
    sudo -u "$APP_USER" python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
fi

# Install dependencies as app user
sudo -u "$APP_USER" bash -c "source venv/bin/activate && pip install --upgrade pip > /dev/null 2>&1 && pip install -r requirements.txt > /dev/null 2>&1"
echo -e "${GREEN}✓ Python dependencies installed${NC}"

# Step 7: Setup .env file
echo "⚙️  Step 7: Configuring environment..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    
    # Generate secret key
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
    sed -i "s|your-super-secret-key-change-this-in-production|$SECRET_KEY|g" .env
    sed -i "s|TEMP_DIR=./backend/temp|TEMP_DIR=$TEMP_DIR|g" .env
    
    chown "$APP_USER:$APP_USER" .env
    chmod 600 .env
    echo -e "${GREEN}✓ .env file created and secured${NC}"
else
    echo -e "${YELLOW}→ .env file already exists${NC}"
fi

# Step 8: Setup Systemd service
echo "⚙️  Step 8: Creating systemd service..."
cat > /etc/systemd/system/video-downloader.service <<EOF
[Unit]
Description=3D Video Downloader API
After=network.target

[Service]
Type=notify
User=$APP_USER
WorkingDirectory=$APP_DIR/backend
ExecStart=$APP_DIR/backend/venv/bin/python -m uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
Restart=on-failure
RestartSec=10s
StandardOutput=journal
StandardError=journal

NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=yes
ReadWritePaths=$TEMP_DIR

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable video-downloader > /dev/null 2>&1
echo -e "${GREEN}✓ Systemd service created${NC}"

# Step 9: Configure Nginx
echo "🌐 Step 9: Configuring Nginx..."
cp "$APP_DIR/nginx/nginx.conf" /etc/nginx/sites-available/video-downloader

# Remove default site if exists
if [ -L /etc/nginx/sites-enabled/default ]; then
    rm /etc/nginx/sites-enabled/default
fi

# Create symlink
if [ ! -L /etc/nginx/sites-enabled/video-downloader ]; then
    ln -s /etc/nginx/sites-available/video-downloader /etc/nginx/sites-enabled/
fi

# Test Nginx config
if ! nginx -t > /dev/null 2>&1; then
    echo -e "${RED}❌ Nginx configuration error${NC}"
    nginx -t
    exit 1
fi

echo -e "${GREEN}✓ Nginx configured${NC}"

# Step 10: Setup SSL (Let's Encrypt)
echo "🔐 Step 10: SSL Certificate Setup"
echo "Please provide your domain name (or press Enter to skip):"
read -p "Domain name (e.g., example.com): " DOMAIN

if [ ! -z "$DOMAIN" ]; then
    if ! command -v certbot &> /dev/null; then
        apt install -y certbot python3-certbot-nginx > /dev/null 2>&1
        echo -e "${GREEN}✓ Certbot installed${NC}"
    fi
    
    # Update Nginx config with domain
    sed -i "s|server_name _;|server_name $DOMAIN www.$DOMAIN;|g" /etc/nginx/sites-available/video-downloader
    
    # Get certificate
    certbot certonly --nginx -d "$DOMAIN" -d "www.$DOMAIN" --non-interactive --agree-tos --email admin@$DOMAIN
    echo -e "${GREEN}✓ SSL certificate configured${NC}"
    
    # Enable auto-renewal
    systemctl enable certbot.timer > /dev/null 2>&1
else
    echo -e "${YELLOW}→ Skipping SSL setup (configure manually later)${NC}"
fi

# Step 11: Configure Firewall
echo "🔥 Step 11: Configuring firewall..."
if ! command -v ufw &> /dev/null; then
    apt install -y ufw > /dev/null 2>&1
fi

# Enable UFW
ufw --force enable > /dev/null 2>&1

# Allow SSH
ufw allow 22/tcp > /dev/null 2>&1

# Allow HTTP/HTTPS
ufw allow 80/tcp > /dev/null 2>&1
ufw allow 443/tcp > /dev/null 2>&1

echo -e "${GREEN}✓ Firewall configured${NC}"

# Step 12: Setup logging
echo "📝 Step 12: Setting up logging..."
cat > /etc/logrotate.d/video-downloader <<EOF
/var/log/nginx/video-downloader*.log {
    daily
    rotate 7
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    sharedscripts
    postrotate
        systemctl reload nginx > /dev/null 2>&1 || true
    endscript
}
EOF
echo -e "${GREEN}✓ Log rotation configured${NC}"

# Step 13: Start services
echo "🚀 Step 13: Starting services..."
systemctl start video-downloader
systemctl start nginx

sleep 2

# Check if services are running
if systemctl is-active --quiet video-downloader && systemctl is-active --quiet nginx; then
    echo -e "${GREEN}✓ Services started successfully${NC}"
else
    echo -e "${RED}❌ Error starting services${NC}"
    echo "Check logs:"
    echo "  systemctl status video-downloader"
    echo "  nginx -t"
    exit 1
fi

# Final summary
echo ""
echo "✅ Deployment Complete!"
echo "======================"
echo ""
echo "Server Information:"
echo "  App Directory: $APP_DIR"
echo "  Temp Directory: $TEMP_DIR"
echo "  App User: $APP_USER"
echo "  Python Version: $(python3 --version)"
echo ""
echo "Services:"
echo "  Backend: http://localhost:8000/api/health"
echo "  Frontend: http://localhost/"
echo ""
echo "Useful Commands:"
echo "  View logs: journalctl -u video-downloader -f"
echo "  Stop backend: systemctl stop video-downloader"
echo "  Start backend: systemctl start video-downloader"
echo "  Restart Nginx: systemctl restart nginx"
echo "  Check disk: du -sh $TEMP_DIR"
echo ""
echo "Next Steps:"
echo "1. Configure your domain in Nginx config"
echo "2. Enable SSL certificate"
echo "3. Monitor logs for errors"
echo "4. Test: curl http://localhost:8000/api/health"
echo ""
echo "For more help, see docs/DEPLOYMENT.md"
echo ""
