"""URL validation utilities."""

import re
from urllib.parse import urlparse
from config import get_settings

settings = get_settings()


def is_valid_url(url: str) -> bool:
    """
    Validate if the URL is a valid HTTP(S) URL.
    
    Args:
        url: URL string to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    try:
        result = urlparse(url)
        return all([result.scheme in ['http', 'https'], result.netloc])
    except Exception:
        return False


def is_supported_platform(url: str) -> bool:
    """
    Check if the URL is from a supported platform.
    
    Args:
        url: URL string to check
        
    Returns:
        bool: True if supported, False otherwise
    """
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.lower().replace('www.', '')
        
        for platform in settings.SUPPORTED_PLATFORMS:
            if platform.lower() in domain:
                return True
        return False
    except Exception:
        return False


def sanitize_url(url: str) -> str:
    """
    Sanitize URL by removing potential malicious content.
    
    Args:
        url: URL string to sanitize
        
    Returns:
        str: Sanitized URL
    """
    # Remove extra whitespace
    url = url.strip()
    
    # Remove common tracking parameters
    params_to_remove = ['utm_source', 'utm_medium', 'utm_campaign', 'fbclid', 'gclid']
    
    for param in params_to_remove:
        url = re.sub(f'[?&]{param}=[^&]*', '', url)
    
    return url


def extract_filename(url: str, suggested_name: str = None) -> str:
    """
    Extract a safe filename from URL or use suggested name.
    
    Args:
        url: URL string
        suggested_name: Optional filename suggestion
        
    Returns:
        str: Safe filename
    """
    if suggested_name:
        filename = re.sub(r'[<>:"/\\|?*]', '_', suggested_name)
    else:
        filename = re.sub(r'[<>:"/\\|?*]', '_', url.split('/')[-1])
    
    # Remove multiple underscores and limit length
    filename = re.sub(r'_+', '_', filename)[:255]
    
    return filename if filename else "video_download"


def validate_video_url(url: str) -> dict:
    """
    Comprehensive video URL validation.
    
    Args:
        url: URL to validate
        
    Returns:
        dict: Validation result with status and message
    """
    if not url:
        return {"valid": False, "message": "URL cannot be empty"}
    
    if not is_valid_url(url):
        return {"valid": False, "message": "Invalid URL format"}
    
    if not is_supported_platform(url):
        return {
            "valid": False,
            "message": "Platform not supported. Supported: YouTube, Instagram, TikTok, Facebook, Twitter, Vimeo, etc."
        }
    
    return {"valid": True, "message": "URL is valid"}
