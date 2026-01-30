# 🚀 Quick Start Guide

## 5-Minute Setup (Local Development)

### Windows

**Step 1: Install Python**
- Download from https://www.python.org/downloads/
- Check "Add Python to PATH"
- Click Install

**Step 2: Backend**
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
✅ Backend runs on: `http://localhost:8000`

**Step 3: Frontend (New Terminal)**
```bash
cd frontend
python -m http.server 3000
```
✅ Frontend runs on: `http://localhost:3000`

**Step 4: Open in Browser**
- Go to `http://localhost:3000`
- Paste a YouTube URL
- Click Download

---

### macOS / Linux

**Step 1: Backend**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

**Step 2: Frontend (New Terminal)**
```bash
cd frontend
python3 -m http.server 3000
```

**Step 3: Open Browser**
- Visit `http://localhost:3000`

---

## Configuration

### Basic Setup (Default)
Works out of the box! No configuration needed.

### Custom Settings (.env file)
```bash
cd backend
cp .env.example .env
nano .env  # or edit in your editor
```

**Common settings:**
```
DEBUG=False              # Disable debug mode
RATE_LIMIT_REQUESTS=20  # More requests (default: 10)
WORKERS=2               # Fewer workers (default: 4)
```

---

## Testing

### Test Backend
```bash
curl http://localhost:8000/api/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

### Test Download
```bash
curl -X POST http://localhost:8000/api/download \
  -H "Content-Type: application/json" \
  -d '{"url":"https://www.youtube.com/watch?v=dQw4w9WgXcQ"}'
```

---

## Troubleshooting

### "Backend not available" Error
- Make sure backend is running: `python app.py`
- Check backend is on `http://localhost:8000`
- Check no firewall is blocking port 8000

### "Module not found" Error
```bash
# Make sure you activated venv first
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Then install dependencies
pip install -r requirements.txt
```

### Port Already in Use
```bash
# Kill process on port 8000 (Linux/macOS)
lsof -ti:8000 | xargs kill -9

# Windows - use Task Manager to close Python process
```

### 3D Elements Not Showing
- Try a different browser (Chrome/Edge recommended)
- Update graphics drivers
- Try mobile version (responsive fallback)

---

## Project Structure

```
📁 Project Root
├── 📄 README.md                    # Full documentation
├── 📄 .gitignore
├── 📁 backend/
│   ├── 📄 app.py                  # Main FastAPI app
│   ├── 📄 config.py               # Settings
│   ├── 📄 requirements.txt        # Python dependencies
│   ├── 📄 .env.example           # Environment template
│   └── 📁 utils/                 # Helper functions
├── 📁 frontend/
│   ├── 📄 index.html              # Main page
│   ├── 📁 styles/                 # CSS files
│   ├── 📁 js/                     # JavaScript files
│   └── 📁 assets/                 # Images, fonts
├── 📁 nginx/
│   └── 📄 nginx.conf              # Web server config
├── 📁 scripts/
│   ├── 📄 setup.sh                # Development setup
│   └── 📄 deploy.sh               # Production deployment
└── 📁 docs/
    ├── 📄 DEPLOYMENT.md           # Deployment guide
    ├── 📄 API.md                  # API documentation
    └── 📄 PERFORMANCE.md          # Performance tips
```

---

## What Can You Download?

✅ **YouTube** - Videos, Shorts
✅ **Instagram** - Posts, Reels, Stories
✅ **TikTok** - Videos
✅ **Facebook** - Videos
✅ **Twitter/X** - Videos
✅ **Vimeo** - Videos
✅ **Twitch** - Clips, VODs
✅ **Reddit** - Videos
✅ **Dailymotion** - Videos
✅ **Pinterest** - Videos

---

## Performance

### Recommended Hardware
- **CPU**: 2+ cores (4+ for production)
- **RAM**: 2+ GB (4+ GB for production)
- **Storage**: 50+ GB
- **Internet**: 10+ Mbps

### Download Times
- Small video (5 min): ~30 seconds
- Medium video (30 min): ~2 minutes
- Large video (2+ hours): ~5-10 minutes

*Varies based on internet speed and video size*

---

## Security Notes

⚠️ **Important:**
- This is for **personal use only**
- Respect copyright laws
- Follow platform terms of service
- Creator rights are important

✅ **What We Do:**
- No videos stored permanently
- Auto-cleanup after 1 hour
- No personal data logged
- Secure temporary storage

---

## Common Commands

### Start Backend
```bash
cd backend
source venv/bin/activate
python app.py
```

### Start Frontend
```bash
cd frontend
python -m http.server 3000
```

### View Logs
```bash
# Backend
tail -f backend/app.log

# Or check Flask/FastAPI console output
```

### Stop Services
```bash
# Ctrl + C in each terminal
```

### Reset Everything
```bash
# Remove venv and reinstall
rm -rf backend/venv
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## Deployment

### Simple VPS Deployment (Ubuntu)
```bash
# On your VPS:
sudo bash scripts/deploy.sh
```

See [DEPLOYMENT.md](docs/DEPLOYMENT.md) for detailed steps.

### Docker
```bash
docker build -t video-downloader .
docker run -p 8000:8000 -p 80:80 video-downloader
```

---

## Getting Help

1. **Check logs**: Look at console output or logs
2. **Read docs**:
   - [README.md](README.md) - Overview
   - [docs/API.md](docs/API.md) - API details
   - [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) - Production setup
   - [docs/PERFORMANCE.md](docs/PERFORMANCE.md) - Optimization

3. **Test endpoints**:
   ```bash
   curl http://localhost:8000/api/health
   curl http://localhost:8000/api/info
   ```

4. **Check browser console**:
   - Press F12 or Ctrl+Shift+I
   - Look for errors in Console tab

---

## Next Steps

### After Testing Locally:
1. Read [DEPLOYMENT.md](docs/DEPLOYMENT.md)
2. Configure your VPS/server
3. Deploy using the deployment script
4. Setup domain and SSL
5. Monitor with logs and metrics

### To Customize:
1. Edit colors in `frontend/styles/style.css`
2. Modify animations in `frontend/js/animations.js`
3. Change backend settings in `backend/config.py`
4. Add new endpoints in `backend/app.py`

---

## Resources

- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Three.js Docs**: https://threejs.org/docs/
- **GSAP Docs**: https://greensock.com/gsap/
- **Nginx Docs**: https://nginx.org/en/docs/
- **yt-dlp Docs**: https://github.com/yt-dlp/yt-dlp

---

## License

MIT License - Use freely for personal and commercial projects

---

**🎉 Enjoy your 3D Video Downloader!**

For production deployment questions, see [DEPLOYMENT.md](docs/DEPLOYMENT.md)
