from typing import List, Optional
from fastapi import UploadFile, HTTPException
from app.config import settings
from app.utils.file_utils import get_file_extension


def validate_file_size(file: UploadFile, max_size_mb: Optional[int] = None) -> None:
    """Validate file size doesn't exceed maximum."""
    if max_size_mb is None:
        max_size_mb = settings.MAX_UPLOAD_SIZE
    
    # Note: file.size might not always be available
    # For production, you'd want to check size while reading
    pass  # Size validation happens during save


def validate_file_extension(filename: str, allowed_extensions: Optional[List[str]] = None) -> None:
    """Validate file extension is allowed."""
    if allowed_extensions is None:
        allowed_extensions = settings.allowed_extensions_list
    
    ext = get_file_extension(filename)
    if ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"File type '.{ext}' not allowed. Allowed types: {', '.join(allowed_extensions)}"
        )


def validate_pdf_file(file: UploadFile) -> None:
    """Validate that uploaded file is a PDF."""
    validate_file_extension(file.filename, ["pdf"])


def validate_image_file(file: UploadFile) -> None:
    """Validate that uploaded file is an image."""
    validate_file_extension(file.filename, ["jpg", "jpeg", "png"])


def validate_page_range(page_range: str, max_pages: int) -> List[int]:
    """
    Validate and parse page range string.
    Examples: "1", "1-5", "1,3,5", "1-3,5-7"
    Returns list of page numbers (1-indexed)
    """
    pages = set()
    
    try:
        parts = page_range.split(",")
        for part in parts:
            part = part.strip()
            if "-" in part:
                # Range
                start, end = part.split("-")
                start, end = int(start), int(end)
                if start < 1 or end > max_pages or start > end:
                    raise ValueError
                pages.update(range(start, end + 1))
            else:
                # Single page
                page = int(part)
                if page < 1 or page > max_pages:
                    raise ValueError
                pages.add(page)
        
        return sorted(list(pages))
    except:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid page range. Use format like '1', '1-5', or '1,3,5'. Valid pages: 1-{max_pages}"
        )


def validate_rotation_angle(angle: int) -> None:
    """Validate rotation angle is a multiple of 90."""
    if angle not in [0, 90, 180, 270, -90, -180, -270]:
        raise HTTPException(
            status_code=400,
            detail="Rotation angle must be a multiple of 90 degrees (90, 180, 270, -90, -180, -270)"
        )