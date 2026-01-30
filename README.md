# 🎬 3D Video Downloader - Premium Web Experience

A high-end, 3D-animated video downloader web application with glassmorphism design, neon accents, and smooth animations. Support for YouTube, Instagram, and other popular video platforms.

## 🌟 Features

✨ **3D UI/Visual Design**
- Futuristic glassmorphism + neon accents
- Interactive 3D elements using Three.js
- Floating input card with depth and shadow
- Subtle parallax effects on mouse movement
- Smooth camera-like transitions
- Animated 3D download button with hover feedback
- Dark theme with gradient lighting

🎯 **User Experience**
- Single-screen hero layout
- Intuitive one-click download flow
- 3D loader/progress animations
- Animated 3D error alerts
- Fully responsive (desktop + mobile)

⚙️ **Functionality**
- Accept video URLs (YouTube, Instagram, TikTok, etc.)
- URL validation before processing
- Dynamic file generation and download
- No permanent video storage
- Auto-cleanup after download
- Privacy disclaimer included

🔒 **Backend**
- FastAPI with async processing
- REST API for video download
- Error handling & rate limiting
- Input validation & security measures

🚀 **Deployment Ready**
- Linux/Ubuntu VPS compatible
- Nginx reverse proxy configuration
- Production-optimized settings
- Performance best practices included

## 📂 Project Structure

```
3d-video-downloader/
├── backend/
│   ├── app.py                 # FastAPI application
│   ├── requirements.txt       # Python dependencies
│   ├── .env.example          # Environment variables template
│   ├── config.py             # Configuration settings
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── video_handler.py  # Video download logic
│   │   ├── validators.py     # URL validation
│   │   └── rate_limiter.py   # Rate limiting
│   └── temp/                 # Temporary video storage (auto-cleanup)
├── frontend/
│   ├── index.html            # Main HTML file
│   ├── styles/
│   │   ├── style.css         # Main styles
│   │   ├── animations.css    # Animation definitions
│   │   └── responsive.css    # Mobile responsiveness
│   └── js/
│       ├── main.js           # Main application logic
│       ├── three-setup.js    # Three.js initialization
│       ├── animations.js     # GSAP animations
│       └── api-client.js     # API communication
├── nginx/
│   └── nginx.conf            # Nginx configuration
├── docker/
│   └── Dockerfile            # Docker containerization
├── scripts/
│   ├── deploy.sh             # Deployment script
│   └── setup.sh              # Initial setup script
└── docs/
    ├── DEPLOYMENT.md         # Deployment guide
    ├── API.md               # API documentation
    └── PERFORMANCE.md       # Performance tips

```

## 🚀 Quick Start

### Local Development

**Prerequisites:**
- Python 3.8+
- Node.js (for development server)
- pip package manager

**Backend Setup:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Backend runs on: http://localhost:8000

**Frontend Setup:**
```bash
cd frontend
# Use any simple HTTP server
python -m http.server 3000
# or npx http-server -p 3000
```

Frontend runs on: http://localhost:3000

## 🌐 API Endpoints

### Download Video
```
POST /api/download
Content-Type: application/json

{
  "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
}

Response:
{
  "status": "success",
  "download_url": "/downloads/video_xxx.mp4",
  "filename": "video_xxx.mp4",
  "size": "45.5 MB",
  "duration": 212
}
```

### Health Check
```
GET /api/health

Response:
{
  "status": "healthy",
  "version": "1.0.0"
}
```

## 📦 Deployment

### Using Docker
```bash
docker build -t video-downloader .
docker run -p 8000:8000 -p 80:80 video-downloader
```

### Manual Deployment (Ubuntu/VPS)
See [DEPLOYMENT.md](docs/DEPLOYMENT.md) for detailed steps.

### System Requirements
- **CPU**: 2+ cores
- **RAM**: 2+ GB
- **Storage**: 50+ GB (for temp files)
- **Bandwidth**: Depends on usage

## 🔐 Security Features

✅ URL validation & sanitization
✅ Rate limiting (10 req/min per IP)
✅ CORS protection
✅ Input validation
✅ Temporary file auto-cleanup
✅ Privacy disclaimer
✅ No data logging
✅ HTTPS ready

## ⚡ Performance Optimizations

- Lazy loading of 3D assets
- Optimized texture compression
- GPU-accelerated animations
- Code splitting and minification
- CDN-ready asset structure
- Efficient caching strategies

## 🎨 Customization

### Colors & Theme
Edit `frontend/styles/style.css`:
```css
:root {
  --primary-color: #00d4ff;
  --secondary-color: #ff006e;
  --bg-color: #0a0e27;
  --surface-color: rgba(255, 255, 255, 0.05);
  /* ... more variables */
}
```

### 3D Objects
Edit `frontend/js/three-setup.js` to customize geometry, materials, and animations.

### API Settings
Edit `backend/config.py` for rate limiting, file size limits, etc.

## 📝 Privacy & Legal

⚠️ **Disclaimer**: This tool is for **personal use only**. Users are responsible for respecting copyright laws and terms of service of respective platforms. We do not host copyrighted content.

## 🐛 Troubleshooting

**Videos not downloading?**
- Check internet connection
- Verify URL is correct
- Check backend logs

**3D elements not rendering?**
- Update graphics drivers
- Try a different browser (Chrome recommended)
- Check browser console for errors

**Slow performance?**
- Disable 3D animations (toggle available)
- Clear browser cache
- Check system resources

## 📄 License

MIT License - Free for personal and commercial use

## 🤝 Support

For issues, questions, or feature requests, create an issue in the repository.

---

**Built with ❤️ - High-performance, secure, and visually stunning**
