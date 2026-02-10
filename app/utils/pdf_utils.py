from pypdf import PdfReader, PdfWriter
from typing import Dict, Any


def get_pdf_info(file_path: str) -> Dict[str, Any]:
    """Get information about a PDF file."""
    try:
        reader = PdfReader(file_path)
        
        info = {
            "num_pages": len(reader.pages),
            "encrypted": reader.is_encrypted,
            "metadata": {}
        }
        
        # Extract metadata if available
        if reader.metadata:
            metadata = reader.metadata
            info["metadata"] = {
                "title": metadata.get("/Title", ""),
                "author": metadata.get("/Author", ""),
                "subject": metadata.get("/Subject", ""),
                "creator": metadata.get("/Creator", ""),
                "producer": metadata.get("/Producer", ""),
            }
        
        return info
    except Exception as e:
        return {"error": str(e)}


def validate_pdf(file_path: str) -> bool:
    """Validate if a file is a valid PDF."""
    try:
        reader = PdfReader(file_path)
        # Try to access pages to verify it's valid
        _ = len(reader.pages)
        return True
    except Exception:
        return False


def get_page_count(file_path: str) -> int:
    """Get the number of pages in a PDF."""
    try:
        reader = PdfReader(file_path)
        return len(reader.pages)
    except Exception:
        return 0


def is_pdf_encrypted(file_path: str) -> bool:
    """Check if a PDF is encrypted."""
    try:
        reader = PdfReader(file_path)
        return reader.is_encrypted
    except Exception:
        return False