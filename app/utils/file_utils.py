import os
import uuid
import shutil
from pathlib import Path
from datetime import datetime
from typing import Optional
from fastapi import UploadFile
from app.config import settings


def generate_unique_filename(original_filename: str, prefix: str = "") -> str:
    """Generate a unique filename with timestamp and UUID."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_id = str(uuid.uuid4())[:8]
    extension = Path(original_filename).suffix
    
    if prefix:
        return f"{prefix}_{timestamp}_{unique_id}{extension}"
    return f"{timestamp}_{unique_id}{extension}"


def get_file_extension(filename: str) -> str:
    """Get file extension without the dot."""
    return Path(filename).suffix.lstrip(".").lower()


def is_allowed_file(filename: str) -> bool:
    """Check if file extension is allowed."""
    ext = get_file_extension(filename)
    return ext in settings.allowed_extensions_list


async def save_upload_file(upload_file: UploadFile, directory: str = None) -> str:
    """Save an uploaded file and return the file path."""
    if directory is None:
        directory = settings.UPLOAD_DIR
    
    # Ensure directory exists
    Path(directory).mkdir(parents=True, exist_ok=True)
    
    # Generate unique filename
    filename = generate_unique_filename(upload_file.filename)
    file_path = os.path.join(directory, filename)
    
    # Save file
    with open(file_path, "wb") as buffer:
        content = await upload_file.read()
        buffer.write(content)
    
    return file_path


def cleanup_file(file_path: str) -> bool:
    """Delete a file if it exists."""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
    except Exception as e:
        print(f"Error deleting file {file_path}: {e}")
    return False


def cleanup_directory(directory: str, age_hours: int = 24) -> int:
    """Clean up old files in a directory. Returns number of files deleted."""
    deleted_count = 0
    current_time = datetime.now().timestamp()
    max_age_seconds = age_hours * 3600
    
    try:
        for filename in os.listdir(directory):
            file_path = os.path.join(directory, filename)
            if os.path.isfile(file_path):
                file_age = current_time - os.path.getmtime(file_path)
                if file_age > max_age_seconds:
                    os.remove(file_path)
                    deleted_count += 1
    except Exception as e:
        print(f"Error cleaning directory {directory}: {e}")
    
    return deleted_count


def get_file_size(file_path: str) -> int:
    """Get file size in bytes."""
    return os.path.getsize(file_path)


def get_file_size_mb(file_path: str) -> float:
    """Get file size in MB."""
    return get_file_size(file_path) / (1024 * 1024)


def copy_file(source: str, destination: str) -> bool:
    """Copy a file from source to destination."""
    try:
        shutil.copy2(source, destination)
        return True
    except Exception as e:
        print(f"Error copying file: {e}")
        return False


def move_file(source: str, destination: str) -> bool:
    """Move a file from source to destination."""
    try:
        shutil.move(source, destination)
        return True
    except Exception as e:
        print(f"Error moving file: {e}")
        return False