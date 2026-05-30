import os
import hashlib
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)


def calculate_file_hash(file_path: str) -> str:
    """Calculate SHA256 hash of a file"""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()


def ensure_directory(path: str) -> Path:
    """Ensure directory exists, create if it doesn't"""
    dir_path = Path(path)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path


def format_bytes(bytes_size: int) -> str:
    """Format bytes to human-readable string"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.2f} PB"


def validate_zip_file(file_path: str) -> tuple[bool, Optional[str]]:
    """Validate ZIP file integrity"""
    import zipfile
    
    try:
        with zipfile.ZipFile(file_path, 'r') as zip_ref:
            # Test ZIP integrity
            bad_file = zip_ref.testzip()
            if bad_file:
                return False, f"Corrupted file in ZIP: {bad_file}"
            
            # Check if ZIP contains files
            if len(zip_ref.namelist()) == 0:
                return False, "ZIP file is empty"
            
            # Check for image files
            image_extensions = {'.jpg', '.jpeg', '.png', '.tif', '.tiff', '.bmp'}
            has_images = any(
                Path(name).suffix.lower() in image_extensions 
                for name in zip_ref.namelist()
            )
            
            if not has_images:
                return False, "ZIP file contains no image files"
            
            return True, None
            
    except zipfile.BadZipFile:
        return False, "Invalid ZIP file"
    except Exception as e:
        return False, f"Error validating ZIP: {str(e)}"


def cleanup_old_files(directory: str, max_age_days: int = 7):
    """Remove files older than max_age_days"""
    import time
    
    dir_path = Path(directory)
    if not dir_path.exists():
        return
    
    current_time = time.time()
    max_age_seconds = max_age_days * 24 * 60 * 60
    
    for file_path in dir_path.iterdir():
        if file_path.is_file():
            file_age = current_time - file_path.stat().st_mtime
            if file_age > max_age_seconds:
                try:
                    file_path.unlink()
                    logger.info(f"Cleaned up old file: {file_path}")
                except Exception as e:
                    logger.error(f"Failed to delete {file_path}: {e}")


def get_disk_usage(path: str) -> dict:
    """Get disk usage statistics for a path"""
    import shutil
    
    try:
        total, used, free = shutil.disk_usage(path)
        return {
            "total": format_bytes(total),
            "used": format_bytes(used),
            "free": format_bytes(free),
            "percent_used": (used / total) * 100
        }
    except Exception as e:
        logger.error(f"Failed to get disk usage: {e}")
        return {}
