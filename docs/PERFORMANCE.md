# Performance & Security Best Practices

## Performance Optimization

### Frontend Performance

#### 1. Asset Optimization
```css
/* Minify CSS in production */
/* Use production builds of libraries */
/* Lazy load 3D assets */
```

**Implementation:**
- Three.js library: ~600KB (minified)
- GSAP: ~50KB (minified)
- Total JS: ~100KB
- Total CSS: ~50KB

#### 2. Image Optimization
- Use WebP format where possible
- Compress all images (90% quality)
- Implement responsive images
- Use CDN for asset delivery

#### 3. Code Splitting
```javascript
// Load Three.js only on desktop
if (window.innerWidth > 768) {
    // Load full 3D experience
}
```

#### 4. Caching Strategy
```
Static assets (JS/CSS): 1 year cache (with versioning)
HTML: No cache or 1 hour cache
API calls: No cache (or use localStorage)
Images: 30 days cache
```

#### 5. Compression
- Enable Gzip on server
- Brotli compression for modern browsers
- Minify all assets

### Backend Performance

#### 1. Database Connection Pool
```python
# Use connection pooling for databases if added
pool_size = 20
max_overflow = 40
```

#### 2. Caching
```python
from functools import lru_cache

@lru_cache(maxsize=128)
def get_settings():
    return Settings()
```

#### 3. Async Processing
```python
async def cleanup_old_files():
    # Non-blocking cleanup
    await asyncio.sleep(settings.CLEANUP_INTERVAL)
```

#### 4. Worker Configuration
```
Development: 1 worker
Production: 4-8 workers (2x CPU cores)
```

Adjust in `.env`:
```
WORKERS=4
```

#### 5. Request Optimization
```python
# Streaming large responses
async def get_file_stream(filename):
    async with aiofiles.open(filepath, 'rb') as f:
        while True:
            chunk = await f.read(1024*1024)
            if not chunk:
                break
            yield chunk
```

### Network Performance

#### 1. HTTP/2
Enable HTTP/2 in Nginx:
```nginx
listen 443 ssl http2;
```

#### 2. Keep-Alive
```nginx
keepalive_timeout 65;
keepalive_requests 100;
```

#### 3. Content Delivery
```nginx
# Reduce response size
gzip_min_length 1000;
gzip_types text/plain text/css application/json;
```

#### 4. Connection Optimization
```nginx
# Upstream connection pooling
upstream backend {
    server localhost:8000;
    keepalive 32;
}

# Proxy settings
proxy_http_version 1.1;
proxy_set_header Connection "";
```

### Database Query Optimization

If using database:
```python
# Use indexes on frequently queried columns
CREATE INDEX idx_user_email ON users(email);

# Use EXPLAIN to analyze queries
EXPLAIN SELECT * FROM downloads WHERE user_id = 123;

# Batch operations
INSERT INTO downloads (user_id, video_url) VALUES (...), (...), (...);
```

### Load Testing

```bash
# Using Apache Bench
ab -n 1000 -c 10 http://localhost:8000/api/health

# Using wrk
wrk -t12 -c400 -d30s http://localhost:8000/api/health

# Using Locust (Python)
from locust import HttpUser, task, between

class VideoDownloaderUser(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def health_check(self):
        self.client.get("/api/health")
```

---

## Security Best Practices

### Input Validation

✅ Implemented:
```python
# URL validation
def is_valid_url(url: str) -> bool:
    parsed = urlparse(url)
    return all([parsed.scheme in ['http', 'https'], parsed.netloc])

# Sanitization
def sanitize_url(url: str) -> str:
    url = url.strip()
    # Remove tracking parameters
    return re.sub(r'[?&]utm_source=[^&]*', '', url)
```

### Authentication & Authorization

```python
# If adding auth in future:
from fastapi.security import HTTPBearer

security = HTTPBearer()

@app.get("/api/protected")
async def protected_route(credentials: HTTPAuthCredentials = Depends(security)):
    # Verify token
    verify_token(credentials.credentials)
    return {...}
```

### Rate Limiting

✅ Implemented:
```python
# 10 requests per 60 seconds per IP
# Configurable in config.py
RATE_LIMIT_REQUESTS = 10
RATE_LIMIT_WINDOW = 60
```

Increase for trusted clients:
```python
@app.get("/api/special-endpoint")
async def special(request: Request):
    limiter.is_allowed(request.client.host)
```

### CORS Security

✅ Implemented:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Restrict in production:**
```python
# Only allow your domain
allow_origins=[
    "https://yourdomain.com",
    "https://www.yourdomain.com"
]
```

### SQL Injection Prevention

✅ Implemented:
```python
# Using parameterized queries (when database is added)
query = "SELECT * FROM users WHERE id = ?"
db.execute(query, (user_id,))

# ❌ Never do this:
query = f"SELECT * FROM users WHERE id = {user_id}"
```

### XSS Prevention

✅ Implemented:
```python
# Sanitize user input
from html import escape
filename = escape(filename)
```

### CSRF Protection

```python
from fastapi_csrf_protect import CsrfProtect

@CsrfProtect.load_config
def load_config():
    return CsrfSettings()
```

### Security Headers

✅ Configured in Nginx:
```nginx
add_header X-Frame-Options "SAMEORIGIN";
add_header X-Content-Type-Options "nosniff";
add_header X-XSS-Protection "1; mode=block";
add_header Strict-Transport-Security "max-age=31536000";
add_header Content-Security-Policy "default-src 'self'";
```

### HTTPS/TLS

✅ Ready with:
```nginx
listen 443 ssl http2;
ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
ssl_protocols TLSv1.2 TLSv1.3;
```

### File Upload Security

✅ Implemented:
```python
# Validate file type
ALLOWED_EXTENSIONS = ['mp4', 'webm', 'avi']

# Check file size
MAX_FILE_SIZE = 5 * 1024 * 1024 * 1024  # 5GB

# Prevent path traversal
if '..' in filename or '/' in filename:
    raise ValueError("Invalid filename")
```

### Environment Variables

✅ Implemented:
```bash
# Never commit .env
echo ".env" >> .gitignore

# Use strong secret key
SECRET_KEY=generate-strong-random-string

# Separate development/production configs
.env.development
.env.production
```

### Logging & Monitoring

```python
import logging

logger = logging.getLogger(__name__)

# Log security events
logger.warning(f"Rate limit exceeded for IP: {client_ip}")
logger.error(f"Failed download attempt: {url}")

# Don't log sensitive data
# ❌ logger.info(f"User token: {token}")
# ✅ logger.info("User authenticated")
```

### Dependency Management

```bash
# Check for vulnerabilities
pip install safety
safety check

# Update dependencies regularly
pip install --upgrade -r requirements.txt

# Lock versions in production
pip freeze > requirements.lock
```

### Backup & Disaster Recovery

```bash
#!/bin/bash
# Daily backup script

# Backup configuration
tar -czf /backups/config_$(date +%Y%m%d).tar.gz \
  /var/www/video-downloader/backend/.env

# Verify backup integrity
tar -tzf /backups/config_*.tar.gz > /dev/null && echo "OK" || echo "FAILED"

# Keep only recent backups
find /backups -name "*.tar.gz" -mtime +30 -delete
```

---

## Checklist

### Frontend
- [x] Lazy load 3D assets
- [x] Minify JS/CSS
- [x] Compress images
- [x] Implement caching
- [x] Enable gzip
- [x] Input validation
- [x] XSS prevention
- [x] Error handling

### Backend
- [x] Input sanitization
- [x] Rate limiting
- [x] CORS configuration
- [x] Error handling
- [x] Logging (non-sensitive)
- [x] File validation
- [x] Timeout handling
- [x] Security headers
- [x] HTTPS ready

### Infrastructure
- [x] Nginx configuration
- [x] Systemd service
- [x] Firewall rules
- [x] SSL/TLS setup
- [x] Log rotation
- [x] Monitoring
- [x] Backup strategy
- [x] Documentation

### Monitoring Metrics

Track these in production:
```
CPU Usage: < 60%
Memory: < 80%
Disk: < 85%
Response Time: < 2s
Error Rate: < 0.1%
Requests/sec: Monitor spikes
```

Use tools:
- **Prometheus** - Metrics collection
- **Grafana** - Visualization
- **AlertManager** - Notifications
- **ELK Stack** - Log analysis

---

## Regular Maintenance

### Weekly
```bash
# Check logs for errors
grep ERROR /var/log/syslog | tail -20

# Monitor disk space
df -h
du -sh /var/tmp/video-downloader
```

### Monthly
```bash
# Update dependencies
pip install --upgrade -r requirements.txt

# Security audit
safety check

# Database maintenance
# (if using database)
VACUUM ANALYZE;
```

### Quarterly
```bash
# Full security review
# Performance analysis
# Backup restoration test
tar -tzf /backups/config_*.tar.gz
```

---

## Advanced Security

### DDoS Protection

```nginx
# Rate limiting per IP
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;

location /api/ {
    limit_req zone=api_limit burst=20 nodelay;
}
```

### Web Application Firewall (WAF)

```bash
# Using ModSecurity with Nginx
sudo apt install libnginx-mod-modsecurity
```

### Container Security

```dockerfile
# Run as non-root
RUN useradd -m appuser
USER appuser

# Use security scanning
docker scan video-downloader:latest
```

### Zero Trust Architecture

```python
# Verify every request
# Never trust IP alone
# Implement mutual TLS if needed

@app.middleware("http")
async def verify_request(request: Request, call_next):
    # Verify origin
    # Check headers
    # Rate limit
    return await call_next(request)
```

---

For more details, see DEPLOYMENT.md and API.md documentation.
