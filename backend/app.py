"""
3D Video Downloader - FastAPI Backend
A high-performance video downloader with rate limiting and auto-cleanup.
"""

import os
import logging
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request, BackgroundTasks
from fastapi.responses import StreamingResponse, JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from datetime import datetime
from pathlib import Path

from config import get_settings
from utils.validators import validate_video_url, sanitize_url
from utils.rate_limiter import limiter
from utils.video_handler import download_manager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

settings = get_settings()

# Cleanup task reference
cleanup_task = None


async def startup():
    """Initialize on startup."""
    global cleanup_task
    logger.info("🚀 Starting 3D Video Downloader API")
    logger.info(f"📁 Temp directory: {settings.TEMP_DIR}")
    logger.info(f"⚡ Rate limit: {settings.RATE_LIMIT_REQUESTS} req/{settings.RATE_LIMIT_WINDOW}s")
    
    # Start periodic cleanup task
    if settings.CLEANUP_ENABLED:
        cleanup_task = asyncio.create_task(cleanup_loop())
        logger.info("🧹 Cleanup task started")


async def shutdown():
    """Cleanup on shutdown."""
    global cleanup_task
    if cleanup_task:
        cleanup_task.cancel()
        try:
            await cleanup_task
        except asyncio.CancelledError:
            pass
    logger.info("👋 Shutting down gracefully")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle."""
    await startup()
    yield
    await shutdown()


async def cleanup_loop():
    """Periodically cleanup old files."""
    while True:
        try:
            await asyncio.sleep(settings.CLEANUP_INTERVAL)
            deleted = await download_manager.cleanup_old_files()
            if deleted > 0:
                logger.info(f"🧹 Cleanup: Deleted {deleted} old files")
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"Cleanup loop error: {str(e)}")


# Create FastAPI app
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description="High-performance 3D video downloader API",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)

# Request models
class DownloadRequest(BaseModel):
    """Video download request model."""
    url: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
            }
        }


class QualityDownloadRequest(BaseModel):
    """Video download request with quality selection."""
    url: str
    format_id: str = None  # Optional: specific format ID
    quality: str = None    # Optional: quality string (e.g., "720p")
    audio_only: bool = False
    
    class Config:
        json_schema_extra = {
            "example": {
                "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "quality": "720p",
                "audio_only": False
            }
        }


class StreamDownloadRequest(BaseModel):
    """Direct stream download request for client-side download."""
    url: str
    format_id: str = None
    audio_only: bool = False
    
    class Config:
        json_schema_extra = {
            "example": {
                "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "format_id": "22",
                "audio_only": False
            }
        }


# Middleware for rate limiting
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    """Apply rate limiting to requests."""
    # Skip rate limiting for health checks
    if request.url.path == "/api/health":
        return await call_next(request)
    
    # Get client IP
    client_ip = request.client.host
    
    # Check rate limit
    allowed, info = limiter.is_allowed(client_ip)
    
    if not allowed:
        logger.warning(f"⚠️ Rate limit exceeded for IP: {client_ip}")
        return JSONResponse(
            status_code=429,
            content={
                "status": "error",
                "message": "Rate limit exceeded",
                "error_code": "RATE_LIMIT_EXCEEDED",
                "reset_in": info["reset_in"]
            }
        )
    
    # Add rate limit info to response headers
    response = await call_next(request)
    response.headers["X-RateLimit-Remaining"] = str(info["remaining"])
    response.headers["X-RateLimit-Reset"] = str(info["reset_in"])
    
    return response


# API Routes

@app.get("/api/health")
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        dict: Server status information
    """
    return {
        "status": "healthy",
        "version": settings.API_VERSION,
        "timestamp": datetime.now().isoformat(),
        "temp_dir_size": download_manager.get_temp_dir_size(),
        "features": {
            "video_download": True,
            "streaming": True,
            "rate_limiting": settings.RATE_LIMIT_ENABLED,
            "auto_cleanup": settings.CLEANUP_ENABLED
        }
    }


@app.post("/api/video-info")
async def get_video_options(request: DownloadRequest):
    """
    Get video information and available download options.
    
    Args:
        request: Download request with video URL
        
    Returns:
        dict: Video info with available formats
    """
    try:
        # Validate URL
        validation = validate_video_url(request.url)
        if not validation["valid"]:
            logger.warning(f"❌ Invalid URL: {request.url[:50]}... - {validation['message']}")
            raise HTTPException(
                status_code=400,
                detail={
                    "status": "error",
                    "message": validation["message"],
                    "error_code": "INVALID_URL"
                }
            )
        
        logger.info(f"📋 Getting video info for: {request.url[:50]}...")
        
        # Get video information
        result = await download_manager.get_video_info(request.url)
        
        if result.get("status") == "success":
            logger.info(f"✅ Video info retrieved: {result.get('title', 'Unknown')}")
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail={
                    "status": "error",
                    "message": result.get("message", "Failed to get video info"),
                    "error_code": result.get("error_code", "INFO_ERROR")
                }
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Info retrieval error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail={
                "status": "error",
                "message": "Failed to retrieve video information",
                "error_code": "INTERNAL_ERROR"
            }
        )


@app.post("/api/download")
async def download_video(request: DownloadRequest, background_tasks: BackgroundTasks):
    """
    Download video from provided URL.
    
    Args:
        request: Download request with video URL
        background_tasks: Background task manager
        
    Returns:
        dict: Download result with file information
    """
    try:
        # Validate URL
        validation = validate_video_url(request.url)
        if not validation["valid"]:
            logger.warning(f"❌ Invalid URL: {request.url[:50]}... - {validation['message']}")
            raise HTTPException(
                status_code=400,
                detail={
                    "status": "error",
                    "message": validation["message"],
                    "error_code": "INVALID_URL"
                }
            )
        
        logger.info(f"📥 Download requested for: {request.url[:50]}...")
        
        # Download the video
        result = await download_manager.download_video(request.url)
        
        if result["status"] == "success":
            logger.info(f"✅ Download successful: {result['filename']}")
            return {
                "status": "success",
                "filename": result["filename"],
                "size": result["size"],
                "size_bytes": result["size_bytes"],
                "download_url": result["download_url"],
                "message": "Video downloaded successfully. Download link will expire in 1 hour."
            }
        else:
            logger.error(f"❌ Download failed: {result['message']}")
            raise HTTPException(
                status_code=400,
                detail={
                    "status": "error",
                    "message": result.get("message", "Download failed"),
                    "error_code": result.get("error_code", "DOWNLOAD_ERROR")
                }
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail={
                "status": "error",
                "message": "Internal server error",
                "error_code": "INTERNAL_ERROR"
            }
        )


@app.get("/api/download/file/{filename}")
async def download_file(filename: str):
    """
    Stream downloaded video file.
    
    Args:
        filename: Name of the file to download
        
    Returns:
        StreamingResponse: Video file stream
    """
    try:
        # Security: validate filename
        if '..' in filename or '/' in filename or '\\' in filename:
            raise HTTPException(
                status_code=400,
                detail="Invalid filename"
            )
        
        logger.info(f"📤 Streaming file: {filename}")
        
        # Generate file path
        filepath = os.path.join(settings.TEMP_DIR, filename)
        
        if not os.path.exists(filepath):
            logger.warning(f"⚠️ File not found: {filename}")
            raise HTTPException(
                status_code=404,
                detail="File not found or has expired"
            )
        
        # Get file size
        file_size = os.path.getsize(filepath)
        
        return FileResponse(
            filepath,
            media_type='video/mp4',
            filename=filename,
            headers={
                "Content-Disposition": f"attachment; filename={filename}",
                "Content-Length": str(file_size)
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ File stream error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Error streaming file"
        )


@app.post("/api/download-direct")
async def download_direct(request: StreamDownloadRequest, background_tasks: BackgroundTasks):
    """
    Direct stream download endpoint - sends file to browser for local download.
    This endpoint downloads the video/audio temporarily and streams it directly
    to the client's browser for local storage.
    
    Args:
        request: Stream download request with URL and quality selection
        background_tasks: Background task manager for cleanup
        
    Returns:
        StreamingResponse: File stream that browser will download
    """
    try:
        # Validate URL
        validation = validate_video_url(request.url)
        if not validation["valid"]:
            logger.warning(f"❌ Invalid URL: {request.url[:50]}... - {validation['message']}")
            raise HTTPException(
                status_code=400,
                detail={
                    "status": "error",
                    "message": validation["message"],
                    "error_code": "INVALID_URL"
                }
            )
        
        logger.info(f"📥 Direct download requested for: {request.url[:50]}...")
        logger.info(f"Format: {request.format_id}, Audio only: {request.audio_only}")
        
        # Download the file
        download_result = await download_manager.stream_download(
            request.url,
            format_id=request.format_id,
            audio_only=request.audio_only
        )
        
        if download_result["status"] != "success":
            logger.error(f"❌ Download failed: {download_result.get('message')}")
            raise HTTPException(
                status_code=400,
                detail={
                    "status": "error",
                    "message": download_result.get("message", "Download failed"),
                    "error_code": download_result.get("error_code", "DOWNLOAD_ERROR")
                }
            )
        
        filepath = download_result["filepath"]
        filename = download_result["filename"]
        file_size = download_result["size_bytes"]
        mime_type = download_result["mime_type"]
        
        logger.info(f"✅ Download successful: {filename} ({download_result['size']})")
        
        # Determine content type and filename extension
        if request.audio_only:
            content_type = "audio/aac"
            display_filename = filename.replace(".m4a", ".m4a")
        else:
            content_type = "video/mp4"
            display_filename = filename.replace(".mp4", ".mp4")
        
        # Schedule file cleanup after streaming completes
        async def cleanup_after_stream():
            """Cleanup function to delete temp file after download"""
            await asyncio.sleep(settings.STREAM_CLEANUP_DELAY)
            try:
                path = Path(filepath)
                if path.exists():
                    path.unlink()
                    logger.info(f"🧹 Cleaned up temporary file: {filename}")
            except Exception as e:
                logger.error(f"Failed to cleanup file: {str(e)}")
        
        # Add cleanup task
        background_tasks.add_task(cleanup_after_stream)
        
        # Stream the file to client with proper headers for browser download
        async def file_generator():
            """Generate file chunks for streaming"""
            try:
                with open(filepath, 'rb') as f:
                    while True:
                        chunk = f.read(settings.STREAM_CHUNK_SIZE)
                        if not chunk:
                            break
                        yield chunk
                logger.info(f"✅ Stream completed: {filename}")
            except Exception as e:
                logger.error(f"❌ Stream error: {str(e)}")
                raise
        
        # Return streaming response with proper headers for browser download
        return StreamingResponse(
            file_generator(),
            media_type=content_type,
            headers={
                "Content-Disposition": f'attachment; filename="{display_filename}"',
                "Content-Length": str(file_size),
                "Cache-Control": "no-cache, no-store, must-revalidate",
                "Pragma": "no-cache",
                "Expires": "0",
                # Mobile-friendly headers
                "Access-Control-Expose-Headers": "Content-Disposition, Content-Length",
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Direct download error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail={
                "status": "error",
                "message": "Internal server error during download",
                "error_code": "INTERNAL_ERROR"
            }
        )


@app.get("/api/info")
async def get_info():
    """
    Get API information and features.
    
    Returns:
        dict: API information
    """
    return {
        "name": "3D Video Downloader API",
        "version": settings.API_VERSION,
        "description": "High-performance video downloader with 3D UI",
        "features": [
            "Video download from multiple platforms",
            "Real-time streaming",
            "Rate limiting",
            "Automatic cleanup",
            "CORS enabled",
            "Comprehensive error handling"
        ],
        "supported_platforms": settings.SUPPORTED_PLATFORMS,
        "rate_limit": f"{settings.RATE_LIMIT_REQUESTS} requests per {settings.RATE_LIMIT_WINDOW} seconds",
        "max_file_size": f"{settings.MAX_FILE_SIZE / (1024**3):.1f} GB",
        "endpoints": {
            "/api/health": "GET - Health check",
            "/api/info": "GET - API information",
            "/api/download": "POST - Download video",
            "/api/download/file/{filename}": "GET - Stream downloaded file"
        }
    }


@app.get("/")
async def root():
    """Root endpoint redirects to API info."""
    return {
        "message": "3D Video Downloader API",
        "version": settings.API_VERSION,
        "docs": "/docs",
        "api_info": "/api/info",
        "health": "/api/health"
    }


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content=exc.detail if isinstance(exc.detail, dict) else {"status": "error", "message": exc.detail}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions."""
    logger.error(f"❌ Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": "Internal server error",
            "error_code": "INTERNAL_ERROR"
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        app,
        host=settings.HOST,
        port=settings.PORT,
        workers=1,  # Single worker for development
        log_level="info" if not settings.DEBUG else "debug"
    )
