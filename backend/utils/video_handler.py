"""Video download handling utilities."""

import os
import asyncio
import yt_dlp
import aiofiles
from pathlib import Path
from datetime import datetime, timedelta
import logging

from config import get_settings
from utils.validators import sanitize_url, extract_filename

settings = get_settings()
logger = logging.getLogger(__name__)


class VideoDownloadManager:
    """Manages video downloads with cleanup and error handling."""
    
    def __init__(self):
        """Initialize the download manager."""
        self.temp_dir = Path(settings.TEMP_DIR)
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.cleanup_task = None
    
    async def download_video(self, url: str) -> dict:
        """
        Download video from the provided URL.
        
        Args:
            url: Video URL to download
            
        Returns:
            dict: Download result with file info or error
        """
        try:
            # Sanitize URL
            url = sanitize_url(url)
            
            # Generate unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"video_{timestamp}.mp4"
            filepath = self.temp_dir / filename
            
            logger.info(f"Starting download: {url}")
            
            # Configure yt-dlp options
            ydl_opts = {
                'format': 'best[ext=mp4]/best',
                'outtmpl': str(filepath.with_suffix('')),
                'quiet': False,
                'no_warnings': False,
                'socket_timeout': settings.DOWNLOAD_TIMEOUT,
                'retries': settings.MAX_RETRIES,
                'file_access_retries': settings.MAX_RETRIES,
                'http_chunk_size': settings.CHUNK_SIZE,
                'postprocessors': [],  # Simplified: direct download without conversion
            }
            
            # Run download in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                self._download_with_ydl,
                url,
                ydl_opts,
                filepath
            )
            
            if result['success']:
                # Get file size
                file_size = filepath.stat().st_size
                
                # Mark for cleanup
                await self._mark_for_cleanup(str(filepath))
                
                logger.info(f"Download successful: {filename}")
                
                return {
                    "status": "success",
                    "filename": filename,
                    "filepath": str(filepath),
                    "size": self._format_file_size(file_size),
                    "size_bytes": file_size,
                    "download_url": f"/api/download/file/{filename}"
                }
            else:
                return {
                    "status": "error",
                    "message": result.get('error', 'Download failed'),
                    "error_code": "DOWNLOAD_FAILED"
                }
        
        except Exception as e:
            logger.error(f"Download error: {str(e)}")
            return {
                "status": "error",
                "message": str(e),
                "error_code": "INTERNAL_ERROR"
            }
    
    @staticmethod
    def _download_with_ydl(url: str, ydl_opts: dict, filepath: Path) -> dict:
        """
        Internal method to handle yt-dlp download.
        
        Args:
            url: Video URL
            ydl_opts: yt-dlp options
            filepath: Output file path
            
        Returns:
            dict: Result with success status
        """
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                return {"success": True, "info": info}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_file_stream(self, filename: str):
        """
        Get file stream for download.
        
        Args:
            filename: Name of the file to stream
            
        Returns:
            File content generator
        """
        filepath = self.temp_dir / filename
        
        # Security check: prevent path traversal
        if not str(filepath).startswith(str(self.temp_dir)):
            raise ValueError("Invalid file path")
        
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filename}")
        
        async with aiofiles.open(filepath, 'rb') as f:
            while True:
                chunk = await f.read(settings.CHUNK_SIZE)
                if not chunk:
                    break
                yield chunk
    
    async def cleanup_old_files(self) -> int:
        """
        Clean up files older than retention time.
        
        Returns:
            int: Number of files deleted
        """
        if not settings.CLEANUP_ENABLED:
            return 0
        
        deleted_count = 0
        cutoff_time = datetime.now() - timedelta(seconds=settings.FILE_RETENTION_TIME)
        
        try:
            for file in self.temp_dir.glob("video_*"):
                if file.is_file():
                    mtime = datetime.fromtimestamp(file.stat().st_mtime)
                    if mtime < cutoff_time:
                        file.unlink()
                        deleted_count += 1
                        logger.info(f"Deleted old file: {file.name}")
        except Exception as e:
            logger.error(f"Cleanup error: {str(e)}")
        
        return deleted_count
    
    async def _mark_for_cleanup(self, filepath: str) -> None:
        """
        Mark file for cleanup (internally tracked).
        
        Args:
            filepath: Path to file to be cleaned up
        """
        # File will be cleaned up by cleanup_old_files method
        pass
    
    @staticmethod
    def _format_file_size(bytes_size: int) -> str:
        """
        Format bytes size to human-readable format.
        
        Args:
            bytes_size: Size in bytes
            
        Returns:
            str: Formatted size (e.g., "45.5 MB")
        """
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_size < 1024.0:
                return f"{bytes_size:.1f} {unit}"
            bytes_size /= 1024.0
        return f"{bytes_size:.1f} PB"
    
    def get_temp_dir_size(self) -> str:
        """
        Get total size of temp directory.
        
        Returns:
            str: Formatted total size
        """
        total_size = sum(f.stat().st_size for f in self.temp_dir.glob("**/*") if f.is_file())
        return self._format_file_size(total_size)


# Global download manager instance
download_manager = VideoDownloadManager()
