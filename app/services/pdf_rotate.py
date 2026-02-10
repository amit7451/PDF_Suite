import os
from typing import List, Union
from pypdf import PdfReader, PdfWriter
from app.utils.file_utils import generate_unique_filename
from app.config import settings


def rotate_pdf_all_pages(pdf_file: str, angle: int) -> str:
    """
    Rotate all pages in a PDF by the specified angle.
    
    Args:
        pdf_file: Path to the PDF file
        angle: Rotation angle in degrees (90, 180, 270, or negative values)
    
    Returns:
        Path to the rotated PDF
    """
    reader = PdfReader(pdf_file)
    writer = PdfWriter()
    
    for page in reader.pages:
        page.rotate(angle)
        writer.add_page(page)
    
    # Generate output filename
    output_filename = generate_unique_filename("rotated.pdf", prefix="rotated")
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
    
    # Write rotated PDF
    with open(output_path, "wb") as output_file:
        writer.write(output_file)
    
    return output_path


def rotate_pdf_specific_pages(pdf_file: str, page_rotations: dict) -> str:
    """
    Rotate specific pages in a PDF by different angles.
    
    Args:
        pdf_file: Path to the PDF file
        page_rotations: Dictionary mapping page numbers (1-indexed) to rotation angles
                       Example: {1: 90, 3: 180, 5: 270}
    
    Returns:
        Path to the rotated PDF
    """
    reader = PdfReader(pdf_file)
    writer = PdfWriter()
    
    for i, page in enumerate(reader.pages):
        page_num = i + 1  # Convert to 1-indexed
        
        # Rotate if specified for this page
        if page_num in page_rotations:
            page.rotate(page_rotations[page_num])
        
        writer.add_page(page)
    
    # Generate output filename
    output_filename = generate_unique_filename("rotated.pdf", prefix="rotated")
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
    
    # Write rotated PDF
    with open(output_path, "wb") as output_file:
        writer.write(output_file)
    
    return output_path


def rotate_pdf_page_range(pdf_file: str, angle: int, start_page: int = 1, end_page: int = None) -> str:
    """
    Rotate a range of pages in a PDF.
    
    Args:
        pdf_file: Path to the PDF file
        angle: Rotation angle in degrees
        start_page: Starting page number (1-indexed)
        end_page: Ending page number (1-indexed, None for last page)
    
    Returns:
        Path to the rotated PDF
    """
    reader = PdfReader(pdf_file)
    writer = PdfWriter()
    
    total_pages = len(reader.pages)
    if end_page is None:
        end_page = total_pages
    
    for i, page in enumerate(reader.pages):
        page_num = i + 1  # Convert to 1-indexed
        
        # Rotate if within range
        if start_page <= page_num <= end_page:
            page.rotate(angle)
        
        writer.add_page(page)
    
    # Generate output filename
    output_filename = generate_unique_filename("rotated.pdf", prefix="rotated")
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
    
    # Write rotated PDF
    with open(output_path, "wb") as output_file:
        writer.write(output_file)
    
    return output_path


def auto_rotate_pdf(pdf_file: str) -> str:
    """
    Automatically rotate pages to portrait orientation.
    This is a simple heuristic that rotates landscape pages to portrait.
    
    Args:
        pdf_file: Path to the PDF file
    
    Returns:
        Path to the rotated PDF
    """
    reader = PdfReader(pdf_file)
    writer = PdfWriter()
    
    for page in reader.pages:
        # Get page dimensions
        mediabox = page.mediabox
        width = float(mediabox.width)
        height = float(mediabox.height)
        
        # If landscape (width > height), rotate to portrait
        if width > height:
            page.rotate(90)
        
        writer.add_page(page)
    
    # Generate output filename
    output_filename = generate_unique_filename("rotated.pdf", prefix="autorotated")
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
    
    # Write rotated PDF
    with open(output_path, "wb") as output_file:
        writer.write(output_file)
    
    return output_path