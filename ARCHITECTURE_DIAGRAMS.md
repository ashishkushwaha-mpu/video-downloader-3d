# 📊 System Architecture Diagrams

## 1. Request/Response Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        USER DEVICE (Browser)                            │
│                                                                          │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │ Frontend (HTML + JavaScript)                                     │  │
│  │                                                                  │  │
│  │  1. User pastes link: https://youtube.com/watch?v=...          │  │
│  │  2. Clicks "Get Options"                                        │  │
│  │  3. Sees qualities: [360p] [720p] [1080p] [MP3]                │  │
│  │  4. Selects 720p                                               │  │
│  │  5. Clicks "Download"                                          │  │
│  │                                                                  │  │
│  │     await apiClient.downloadDirect(url, "22", false)           │  │
│  │                        ↓                                         │  │
│  │     POST /api/download-direct                                  │  │
│  │     {                                                            │  │
│  │       "url": "https://...",                                    │  │
│  │       "format_id": "22",                                       │  │
│  │       "audio_only": false                                      │  │
│  │     }                                                            │  │
│  │                                                                  │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│                              ↓ (over HTTP/HTTPS)                        │
└─────────────────────────────────────────────────────────────────────────┘
                                ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                    BACKEND SERVER (Python FastAPI)                      │
│                                                                          │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │ Route: /api/download-direct (POST)                              │  │
│  │                                                                  │  │
│  │  1. Validate URL (no invalid domains)                           │  │
│  │  2. Call download_manager.stream_download(...)                  │  │
│  │                                                                  │  │
│  │     ├─ Download with yt-dlp:                                   │  │
│  │     │  format: "22" (specific 720p format)                     │  │
│  │     │  save to: ./backend/temp/video_20260130_211941.mp4       │  │
│  │     │  size: ~50MB                                             │  │
│  │     │                                                            │  │
│  │     └─ Return metadata:                                         │  │
│  │        {                                                         │  │
│  │          "filepath": "./backend/temp/video_...",               │  │
│  │          "filename": "video_...",                              │  │
│  │          "size_bytes": 50000000                                │  │
│  │        }                                                         │  │
│  │                                                                  │  │
│  │  3. Schedule cleanup task (background):                         │  │
│  │     background_tasks.add_task(cleanup_after_stream)            │  │
│  │     └─ After 2 seconds: delete temp file                       │  │
│  │                                                                  │  │
│  │  4. Start streaming to client:                                  │  │
│  │     return StreamingResponse(file_generator(), headers={...})   │  │
│  │                                                                  │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│                                                                          │
│  File Stream Generator:                                                 │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │  Chunk 1 (256KB) ──┐                                             │  │
│  │  Chunk 2 (256KB) ──┼─→ HTTP Response Body                       │  │
│  │  Chunk 3 (256KB) ──┤   (Progressive download)                   │  │
│  │  ...               │                                             │  │
│  │  Chunk N (256KB) ──┘                                             │  │
│  │                                                                  │  │
│  │  Headers:                                                        │  │
│  │  - Content-Type: video/mp4                                      │  │
│  │  - Content-Disposition: attachment; filename="video_..."       │  │
│  │  - Content-Length: 50000000                                     │  │
│  │  - Cache-Control: no-cache                                      │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
                                ↓ (256KB chunks over HTTP/HTTPS)
┌─────────────────────────────────────────────────────────────────────────┐
│                        USER DEVICE (Browser)                            │
│                                                                          │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │ Receiving Stream:                                                │  │
│  │                                                                  │  │
│  │  const response = await fetch(.../api/download-direct, ...)    │  │
│  │  const blob = await response.blob()                            │  │
│  │                                                                  │  │
│  │  Blob in Memory: ████████████████████ 50MB                     │  │
│  │                                                                  │  │
│  │  Trigger Download:                                              │  │
│  │  const url = URL.createObjectURL(blob)                         │  │
│  │  const link = document.createElement('a')                      │  │
│  │  link.href = url                                               │  │
│  │  link.download = "video_..."                                   │  │
│  │  link.click()  ← Simulates click                               │  │
│  │                                                                  │  │
│  │  Browser Download Dialog Appears:                               │  │
│  │  ┌──────────────────────────────┐                              │  │
│  │  │  Save file to:               │                              │  │
│  │  │  [video_20260130_211941]     │                              │  │
│  │  │  Cancel  [Save]              │                              │  │
│  │  └──────────────────────────────┘                              │  │
│  │                                                                  │  │
│  │  User clicks [Save]                                             │  │
│  │         ↓                                                        │  │
│  │  File saved to: ~/Downloads/video_20260130_211941.mp4 ✓       │  │
│  │                                                                  │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘

CLEANUP (After 2 seconds)
┌─────────────────────────────────────────────────────────────────────────┐
│                    BACKEND SERVER (Background Task)                     │
│                                                                          │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │  cleanup_after_stream():                                         │  │
│  │                                                                  │  │
│  │  1. Wait 2 seconds                                              │  │
│  │  2. Delete: ./backend/temp/video_20260130_211941.mp4           │  │
│  │  3. Log: "🧹 Cleaned up temporary file: video_..."             │  │
│  │                                                                  │  │
│  │  ✓ Server storage: 0 bytes                                      │  │
│  │  ✓ No disk accumulation                                         │  │
│  │  ✓ Ready for next download                                      │  │
│  │                                                                  │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. File System Timeline

```
DOWNLOAD LIFECYCLE

T=0s    "Download" button clicked
        └─ POST /api/download-direct sent

T=1s    Backend starts yt-dlp download
        └─ Network I/O downloading video

T=3s    File downloaded: ./backend/temp/video_20260130_211941.mp4 (50MB)
        │
        └─ File exists on disk for 3 seconds

T=3-5s  Backend streams 256KB chunks to browser
        │
        ├─ Chunk 1 ──→ Browser
        ├─ Chunk 2 ──→ Browser
        ├─ Chunk 3 ──→ Browser
        │  ...
        └─ Chunk N ──→ Browser (entire file)

T=5s    Browser receives all data (blob complete)
        │
        ├─ Blob in memory: ~50MB
        └─ Download prompt shown to user

T=5-6s  User interacts with download prompt
        └─ "Save" button clicked by user

T=6s    Browser saves file to Downloads folder
        │
        ├─ ~/Downloads/video_20260130_211941.mp4 (50MB) ✓ Saved
        └─ Blob URL revoked

T=8s    Background cleanup task executes
        │
        ├─ Delete: ./backend/temp/video_20260130_211941.mp4
        └─ ✓ Server storage: 0 bytes

RESULT
├─ User Device: ✓ File in Downloads (50MB)
├─ Server: ✓ Temp file deleted (0 bytes)
└─ Memory: ✓ Blob cleaned up, URL revoked
```

---

## 3. Architecture Overview

```
┌────────────────────────────────────────────────────────────────┐
│                      INTERNET / NETWORK                        │
└────────────────────────────────────────────────────────────────┘
                              ↑↓
         ┌────────────────────┴────────────────────┐
         │                                         │
┌────────▼──────────────────┐         ┌──────────▼─────────────┐
│    USER DEVICE (Client)   │         │  BACKEND SERVER       │
├───────────────────────────┤         ├──────────────────────┤
│                           │         │                      │
│ Browser                   │         │ FastAPI              │
│ ├─ HTML (index.html)      │         │ ├─ app.py           │
│ ├─ CSS (styles/)          │         │ ├─ config.py        │
│ └─ JavaScript             │         │ ├─ utils/           │
│    ├─ api-client.js ──────┼────────→├─   video_handler.py │
│    │  └─ downloadDirect() │         │ │  └─ stream_download│
│    │                      │         │ └─ requirements.txt  │
│    ├─ main.js            │         │                      │
│    │  ├─ downloadVideo() │         │ Database: None       │
│    │  └─ triggerFileDownload()     │ Persistent Files: No │
│    │                      │         │                      │
│    └─ animations.js      │         │ Rate Limiter         │
│                           │         │ ├─ 10 req/60s        │
│  Download Trigger         │         │ └─ Per IP tracking   │
│  ├─ Show prompt          │         │                      │
│  ├─ User confirms        │         │ Temp Directory       │
│  └─ File to Downloads    │         │ ├─ ./backend/temp/   │
│     ✓ Saved on device    │         │ ├─ Auto-cleanup 2s   │
│                           │         │ └─ ~0 bytes always   │
└───────────────────────────┘         └──────────────────────┘
                                       
                                       yt-dlp Integration
                                       ├─ YouTube support
                                       ├─ TikTok support
                                       ├─ Instagram support
                                       └─ Format selection
```

---

## 4. Data Flow Diagram

```
                         ┌─────────────────┐
                         │  Video URL      │
                         │(from clipboard) │
                         └────────┬────────┘
                                  │
                    ┌─────────────▼──────────────┐
                    │   URL Validation           │
                    │ (supported platforms only)│
                    └─────────────┬──────────────┘
                                  │
                    ┌─────────────▼──────────────┐
                    │ Rate Limit Check           │
                    │ (10 req/60s per IP)        │
                    └─────────────┬──────────────┘
                                  │
                    ┌─────────────▼──────────────┐
                    │ Format Selection           │
                    │ (user chooses quality)     │
                    └─────────────┬──────────────┘
                                  │
                    ┌─────────────▼──────────────┐
                    │ POST /api/download-direct  │
                    │ ├─ URL                     │
                    │ ├─ format_id               │
                    │ └─ audio_only flag         │
                    └─────────────┬──────────────┘
                                  │
                    ┌─────────────▼──────────────┐
                    │ Download with yt-dlp       │
                    │ ├─ Fetch video info        │
                    │ ├─ Select format           │
                    │ └─ Download to temp dir    │
                    └─────────────┬──────────────┘
                                  │
                    ┌─────────────▼──────────────┐
                    │ Stream in Chunks           │
                    │ ├─ 256KB per chunk         │
                    │ ├─ Set headers             │
                    │ └─ Send to browser         │
                    └─────────────┬──────────────┘
                                  │
                    ┌─────────────▼──────────────┐
                    │ Browser Receives Blob      │
                    │ ├─ Accumulate in memory    │
                    │ └─ Create ObjectURL        │
                    └─────────────┬──────────────┘
                                  │
                    ┌─────────────▼──────────────┐
                    │ Trigger Download           │
                    │ ├─ Simulate link click     │
                    │ ├─ Show save dialog        │
                    │ └─ User confirms save      │
                    └─────────────┬──────────────┘
                                  │
                    ┌─────────────▼──────────────┐
                    │ File Saved Locally ✓       │
                    │ ~/Downloads/video_...     │
                    └─────────────┬──────────────┘
                                  │
                    ┌─────────────▼──────────────┐
                    │ Cleanup Task (Background)  │
                    │ ├─ Wait 2 seconds          │
                    │ ├─ Delete temp file        │
                    │ └─ Server storage: 0 bytes │
                    └─────────────────────────────┘
```

---

## 5. Mobile vs Desktop Flow

```
DESKTOP BROWSER                    MOBILE BROWSER (Android)
═══════════════════════════════════════════════════════════════

User clicks Download              User clicks Download
       ↓                                 ↓
Browser triggers download         Browser processes download
       ↓                                 ↓
Download manager opens            Android download manager
       ↓                                 ↓
"Save As" dialog appears          File auto-saves to:
       ↓                          /Downloads/video_...
User selects location                   ↓
       ↓                          Notification appears
File saves to chosen              (user can open in app)
location (e.g., Downloads)

═══════════════════════════════════════════════════════════════

MOBILE BROWSER (iOS)
════════════════════════════════════════════

User clicks Download
       ↓
iOS download manager
       ↓
Option 1: "Save to Files"
       └─→ File saved to device storage
       
Option 2: "Open In..."
       └─→ Choose app (Photos, VLC, etc.)
       └─→ File opened in selected app
```

---

## 6. Server Storage Timeline (Before vs After)

```
BEFORE (Server Storage Model)
══════════════════════════════════════════════════════════════

User 1 downloads video (50MB)
├─ T=0-5s: Download
└─ File saved: /server/downloads/video_1.mp4 (50MB)
   ├─ Day 1: 50MB
   ├─ Day 2: 50MB
   ├─ Day 3: 50MB
   └─ Day 10: 50MB (user forgets)
   └─ Result: Server disk grows

User 2 downloads video (100MB)
├─ T=5-20s: Download
└─ File saved: /server/downloads/video_2.mp4 (100MB)
   ├─ Day 1: 150MB total
   ├─ Day 2: 150MB total
   ├─ Day 3: 150MB total
   ...
   └─ Result: Server disk keeps growing

Monthly server disk: 500MB → 1GB → 2GB → PROBLEM!


AFTER (Local Download Model)
══════════════════════════════════════════════════════════════

User 1 downloads video (50MB)
├─ T=0-5s: Download
├─ T=5s: File to user device
├─ T=5-7s: Backend temp file
└─ T=7s+: File deleted from server ✓
   
User 2 downloads video (100MB)
├─ T=0-5s: Download
├─ T=5s: File to user device
├─ T=5-7s: Backend temp file
└─ T=7s+: File deleted from server ✓

Monthly server disk: 0 MB → 0 MB → 0 MB → ✓ Perfect!
Server storage used for temp: Always < 100MB (concurrent streams)
```

---

## 7. Request/Response Headers

```
REQUEST
═══════════════════════════════════════════════════════════════

POST /api/download-direct HTTP/1.1
Host: localhost:8000
Content-Type: application/json
Content-Length: 112
Origin: http://localhost:5500

{
  "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
  "format_id": "22",
  "audio_only": false
}


RESPONSE
═══════════════════════════════════════════════════════════════

HTTP/1.1 200 OK
Content-Type: video/mp4
Content-Length: 50000000
Content-Disposition: attachment; filename="video_20260130_211941.mp4"
Cache-Control: no-cache, no-store, must-revalidate
Pragma: no-cache
Expires: 0
Access-Control-Allow-Origin: *
Access-Control-Expose-Headers: Content-Disposition, Content-Length
Transfer-Encoding: chunked

[256KB binary chunk 1]
[256KB binary chunk 2]
[256KB binary chunk 3]
...
[256KB binary chunk N]


BROWSER PROCESSES
═══════════════════════════════════════════════════════════════

1. Detects Content-Type: video/mp4
2. Reads Content-Disposition: attachment
3. Extracts filename: "video_20260130_211941.mp4"
4. Shows download prompt
5. User clicks "Save"
6. File streams to Downloads folder
```

---

This comprehensive visual guide shows exactly how the system works at every level!
