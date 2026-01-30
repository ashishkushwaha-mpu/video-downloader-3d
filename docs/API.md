# API Documentation

## Base URL

**Development:** `http://localhost:8000`
**Production:** `https://yourdomain.com`

---

## Authentication

No authentication required for public endpoints. Rate limiting is applied per IP address.

---

## Endpoints

### 1. Health Check

Check if the API is running and healthy.

**Request:**
```
GET /api/health
```

**Response (200 OK):**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-01-30T10:30:00.000Z",
  "temp_dir_size": "1.2 GB",
  "features": {
    "video_download": true,
    "streaming": true,
    "rate_limiting": true,
    "auto_cleanup": true
  }
}
```

---

### 2. Download Video

Download a video from the provided URL.

**Request:**
```
POST /api/download
Content-Type: application/json

{
  "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
}
```

**Response (200 OK - Success):**
```json
{
  "status": "success",
  "filename": "video_20240130_103000.mp4",
  "size": "45.5 MB",
  "size_bytes": 47744000,
  "download_url": "/api/download/file/video_20240130_103000.mp4",
  "message": "Video downloaded successfully. Download link will expire in 1 hour."
}
```

**Response (400 Bad Request - Validation Error):**
```json
{
  "status": "error",
  "message": "Platform not supported. Supported: YouTube, Instagram, TikTok, Facebook, Twitter, Vimeo, etc.",
  "error_code": "INVALID_URL"
}
```

**Response (429 Too Many Requests - Rate Limited):**
```json
{
  "status": "error",
  "message": "Rate limit exceeded",
  "error_code": "RATE_LIMIT_EXCEEDED",
  "reset_in": 45
}
```

**Response (500 Internal Server Error):**
```json
{
  "status": "error",
  "message": "Internal server error",
  "error_code": "INTERNAL_ERROR"
}
```

#### Parameters:
- `url` (string, required): Valid HTTP(S) URL to video

#### Response Headers:
- `X-RateLimit-Remaining`: Number of requests remaining
- `X-RateLimit-Reset`: Seconds until rate limit resets

#### Rate Limiting:
- 10 requests per 60 seconds per IP
- Cooldown: 60 seconds after limit exceeded

#### Supported Platforms:
- YouTube (youtube.com, youtu.be)
- Instagram
- TikTok
- Facebook
- Twitter / X
- Vimeo
- Dailymotion
- Twitch
- Reddit
- Pinterest

---

### 3. Download File

Stream/download a previously downloaded video file.

**Request:**
```
GET /api/download/file/{filename}
```

**Response (200 OK):**
```
Content-Type: video/mp4
Content-Disposition: attachment; filename=video_20240130_103000.mp4
Content-Length: 47744000

[Binary video data...]
```

**Response (404 Not Found):**
```json
{
  "status": "error",
  "message": "File not found or has expired"
}
```

#### Parameters:
- `filename` (string, required): Name of file returned from /api/download

#### Notes:
- Files expire after 1 hour (configurable)
- Use streaming for large files
- Supports resume/partial downloads
- Direct browser downloads

---

### 4. API Information

Get API features and supported platforms.

**Request:**
```
GET /api/info
```

**Response (200 OK):**
```json
{
  "name": "3D Video Downloader API",
  "version": "1.0.0",
  "description": "High-performance video downloader with 3D UI",
  "features": [
    "Video download from multiple platforms",
    "Real-time streaming",
    "Rate limiting",
    "Automatic cleanup",
    "CORS enabled",
    "Comprehensive error handling"
  ],
  "supported_platforms": [
    "youtube.com",
    "youtu.be",
    "instagram.com",
    "tiktok.com",
    "facebook.com",
    "twitter.com",
    "x.com",
    "vimeo.com",
    "dailymotion.com",
    "twitch.tv",
    "reddit.com",
    "pinterest.com"
  ],
  "rate_limit": "10 requests per 60 seconds",
  "max_file_size": "5.0 GB",
  "endpoints": {
    "/api/health": "GET - Health check",
    "/api/info": "GET - API information",
    "/api/download": "POST - Download video",
    "/api/download/file/{filename}": "GET - Stream downloaded file"
  }
}
```

---

## Error Codes

| Code | Meaning | Status |
|------|---------|--------|
| INVALID_URL | URL format invalid or not supported | 400 |
| RATE_LIMIT_EXCEEDED | Too many requests from IP | 429 |
| DOWNLOAD_FAILED | Video download failed | 400 |
| FILE_NOT_FOUND | File expired or doesn't exist | 404 |
| INTERNAL_ERROR | Server error | 500 |

---

## Examples

### cURL Examples

**Download video:**
```bash
curl -X POST http://localhost:8000/api/download \
  -H "Content-Type: application/json" \
  -d '{"url":"https://www.youtube.com/watch?v=dQw4w9WgXcQ"}'
```

**Get health status:**
```bash
curl http://localhost:8000/api/health
```

**Download file:**
```bash
curl -O http://localhost:8000/api/download/file/video_20240130_103000.mp4
```

### JavaScript/Fetch Examples

**Download video:**
```javascript
const response = await fetch('http://localhost:8000/api/download', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    url: 'https://www.youtube.com/watch?v=dQw4w9WgXcQ'
  })
});

const data = await response.json();
console.log(data);
```

**Download file:**
```javascript
const response = await fetch('http://localhost:8000/api/download/file/video_20240130_103000.mp4');
const blob = await response.blob();

const url = window.URL.createObjectURL(blob);
const link = document.createElement('a');
link.href = url;
link.download = 'video.mp4';
link.click();
```

### Python Examples

**Download video:**
```python
import requests

response = requests.post('http://localhost:8000/api/download', json={
    'url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ'
})

data = response.json()
print(data)
```

**Download file:**
```python
import requests

response = requests.get('http://localhost:8000/api/download/file/video_20240130_103000.mp4')

with open('video.mp4', 'wb') as f:
    f.write(response.content)
```

---

## Rate Limiting

**Limits:**
- 10 requests per 60 seconds per IP
- Burst allowed: 0 (strict)

**Headers:**
```
X-RateLimit-Remaining: 9
X-RateLimit-Reset: 45
```

**When limited (429):**
```json
{
  "status": "error",
  "message": "Rate limit exceeded",
  "error_code": "RATE_LIMIT_EXCEEDED",
  "reset_in": 45
}
```

---

## CORS

CORS is enabled for:
- `http://localhost:3000`
- `http://localhost:8000`
- `http://127.0.0.1:3000`
- `http://127.0.0.1:8000`

Add more in `backend/.env` if needed.

---

## Performance Tips

1. **Use streaming for large files:** Set `Range` headers for partial downloads
2. **Implement retry logic:** Retry on 5xx errors
3. **Cache health checks:** Don't check health on every request
4. **Batch requests carefully:** Respect rate limits
5. **Compress data:** Frontend should use gzip

---

## Security

- **HTTPS:** Always use HTTPS in production
- **Input validation:** All URLs are validated and sanitized
- **Rate limiting:** Protects against abuse
- **CORS:** Limited to trusted origins
- **No logging:** User data is not logged
- **Auto-cleanup:** Files auto-delete after expiration

---

## Monitoring

Monitor these endpoints for health:

```bash
# Every 30 seconds
curl http://localhost:8000/api/health

# Check disk usage
curl http://localhost:8000/api/health | jq '.temp_dir_size'
```

---

## Version History

### v1.0.0 (Current)
- Initial release
- Support for multiple platforms
- Rate limiting
- Auto-cleanup
- CORS enabled

---

## Support

For issues or questions:
1. Check the README.md
2. Review logs: `journalctl -u video-downloader -f`
3. Test endpoint: `curl http://localhost:8000/api/health`
4. Check rate limit: See response headers
