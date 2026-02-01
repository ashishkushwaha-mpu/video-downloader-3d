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
    
    async def get_video_info(self, url: str) -> dict:
        """
        Get video information (title, formats, duration, etc.).
        
        Args:
            url: Video URL
            
        Returns:
            dict: Video information with available formats
        """
        try:
            # Sanitize URL
            url = sanitize_url(url)
            
            logger.info(f"Getting info for: {url}")
            
            # Configure yt-dlp options for info extraction
            ydl_opts = {
                'quiet': False,
                'no_warnings': False,
                'socket_timeout': settings.DOWNLOAD_TIMEOUT,
                'extract_flat': False,
            }
            
            # Run info extraction in thread pool
            loop = asyncio.get_event_loop()
            info = await loop.run_in_executor(
                None,
                self._extract_info_with_ydl,
                url,
                ydl_opts
            )
            
            return info
        
        except Exception as e:
            logger.error(f"Info extraction error: {str(e)}")
            return {
                "status": "error",
                "message": str(e),
                "error_code": "INFO_EXTRACTION_FAILED"
            }
    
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
    
    @staticmethod
    def _extract_info_with_ydl(url: str, ydl_opts: dict) -> dict:
        """
        Internal method to extract video info without downloading.
        
        Args:
            url: Video URL
            ydl_opts: yt-dlp options
            
        Returns:
            dict: Video information with formats
        """
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                # Extract available formats
                formats = []
                audio_formats = []
                
                if 'formats' in info:
                    for fmt in info['formats']:
                        # Video formats
                        if fmt.get('vcodec') != 'none' and fmt.get('ext') in ['mp4', 'webm', 'mkv', 'flv']:
                            height = fmt.get('height')
                            width = fmt.get('width')
                            fps = fmt.get('fps', 30)
                            filesize = fmt.get('filesize', 0)
                            
                            if height:
                                formats.append({
                                    'format_id': fmt.get('format_id'),
                                    'quality': f"{height}p",
                                    'height': height,
                                    'width': width,
                                    'fps': fps,
                                    'ext': fmt.get('ext'),
                                    'filesize': filesize,
                                    'filesize_str': VideoDownloadManager._format_file_size(filesize) if filesize else 'Unknown',
                                    'codec': fmt.get('vcodec', 'unknown')
                                })
                        
                        # Audio formats
                        if fmt.get('acodec') != 'none' and fmt.get('vcodec') == 'none':
                            ext = fmt.get('ext')
                            if ext in ['m4a', 'mp3', 'wav', 'aac']:
                                filesize = fmt.get('filesize', 0)
                                audio_formats.append({
                                    'format_id': fmt.get('format_id'),
                                    'ext': ext,
                                    'abr': fmt.get('abr'),
                                    'filesize': filesize,
                                    'filesize_str': VideoDownloadManager._format_file_size(filesize) if filesize else 'Unknown',
                                    'codec': fmt.get('acodec', 'unknown')
                                })
                
                # Remove duplicates and sort
                seen = set()
                unique_formats = []
                for fmt in sorted(formats, key=lambda x: x.get('height', 0), reverse=True):
                    key = fmt.get('height')
                    if key not in seen:
                        seen.add(key)
                        unique_formats.append(fmt)
                
                return {
                    "status": "success",
                    "title": info.get('title', 'Unknown'),
                    "uploader": info.get('uploader', 'Unknown'),
                    "duration": info.get('duration', 0),
                    "thumbnail": info.get('thumbnail'),
                    "description": info.get('description', ''),
                    "video_formats": unique_formats[:5],  # Top 5 qualities
                    "audio_formats": audio_formats[:3],   # Top 3 audio options
                    "default_format": unique_formats[0] if unique_formats else None
                }
        except Exception as e:
            logger.error(f"Info extraction error: {str(e)}")
            return {
                "status": "error",
                "message": str(e),
                "error_code": "INFO_EXTRACTION_FAILED"
            }
    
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
    
    async def stream_download(self, url: str, format_id: str = None, audio_only: bool = False):
        """
        Download video and prepare for streaming to client.
        
        Args:
            url: Video URL
            format_id: Specific format ID to download (if None, uses best)
            audio_only: Download audio only
            
        Returns:
            dict: Contains filepath and metadata for streaming
        """
        try:
            # Sanitize URL
            url = sanitize_url(url)
            
            # Generate unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S%f")[:-3]
            
            if audio_only:
                filename = f"audio_{timestamp}.m4a"
                ext = "m4a"
            else:
                filename = f"video_{timestamp}.mp4"
                ext = "mp4"
            
            filepath = self.temp_dir / filename
            
            logger.info(f"Starting stream download: {url}")
            logger.info(f"Format ID: {format_id}, Audio only: {audio_only}")
            
            # Configure yt-dlp options
            if audio_only:
                format_str = format_id or 'bestaudio'
            else:
                # Use specific format or best mp4
                if format_id:
                    format_str = format_id
                else:
                    format_str = 'best[ext=mp4]/best'
            
            ydl_opts = {
                'format': format_str,
                'outtmpl': str(filepath.with_suffix('')),
                'quiet': False,
                'no_warnings': False,
                'socket_timeout': settings.DOWNLOAD_TIMEOUT,
                'retries': settings.MAX_RETRIES,
                'file_access_retries': settings.MAX_RETRIES,
                'http_chunk_size': settings.CHUNK_SIZE,
                'postprocessors': [
                    {
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'aac',
                        'preferredquality': '192',
                        'nopostprocessor': False,
                    } if audio_only else {}
                ] if audio_only else [],
                'keep_fragments': False,
                'quiet': True,
                'no_warnings': True,
                'progress_hooks': [],
            }
            
            # Remove empty postprocessor
            if ydl_opts['postprocessors'] and not ydl_opts['postprocessors'][0]:
                ydl_opts['postprocessors'] = []
            
            # Run download in thread pool
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                self._download_with_ydl,
                url,
                ydl_opts,
                filepath
            )
            
            if result['success']:
                # Verify file exists and get metadata
                if filepath.exists():
                    file_size = filepath.stat().st_size
                    logger.info(f"Stream download successful: {filename} ({self._format_file_size(file_size)})")
                    
                    return {
                        "status": "success",
                        "filename": filename,
                        "filepath": str(filepath),
                        "size_bytes": file_size,
                        "size": self._format_file_size(file_size),
                        "mime_type": "audio/aac" if audio_only else "video/mp4",
                        "format_id": format_id or "best"
                    }
                else:
                    raise FileNotFoundError(f"Downloaded file not found: {filepath}")
            else:
                return {
                    "status": "error",
                    "message": result.get('error', 'Download failed'),
                    "error_code": "DOWNLOAD_FAILED"
                }
        
        except Exception as e:
            logger.error(f"Stream download error: {str(e)}")
            return {
                "status": "error",
                "message": str(e),
                "error_code": "STREAM_DOWNLOAD_FAILED"
            }
    
    async def cleanup_file_async(self, filepath: str, delay: float = None) -> None:
        """
        Asynchronously cleanup a file after delay.
        
        Args:
            filepath: Path to file to delete
            delay: Delay before deletion in seconds (uses config default if None)
        """
        if delay is None:
            delay = settings.STREAM_CLEANUP_DELAY
        
        await asyncio.sleep(delay)
        
        try:
            path = Path(filepath)
            if path.exists():
                path.unlink()
                logger.info(f"Deleted temporary file: {path.name}")
        except Exception as e:
            logger.error(f"Failed to cleanup file {filepath}: {str(e)}")
    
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
