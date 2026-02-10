import os
from typing import List, Union
from pypdf import PdfReader, PdfWriter
from app.utils.file_utils import generate_unique_filename
from app.config import settings


def split_pdf_all_pages(pdf_file: str) -> List[str]:
    """
    Split a PDF into individual pages.
    
    Args:
        pdf_file: Path to the PDF file to split
    
    Returns:
        List of paths to the individual page PDFs
    """
    reader = PdfReader(pdf_file)
    output_files = []
    
    for i, page in enumerate(reader.pages):
        writer = PdfWriter()
        writer.add_page(page)
        
        # Generate output filename
        output_filename = generate_unique_filename(f"page_{i+1}.pdf", prefix="split")
        output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
        
        # Write page to file
        with open(output_path, "wb") as output_file:
            writer.write(output_file)
        
        output_files.append(output_path)
    
    return output_files


def split_pdf_by_range(pdf_file: str, page_ranges: List[str]) -> List[str]:
    """
    Split PDF by specific page ranges.
    
    Args:
        pdf_file: Path to the PDF file to split
        page_ranges: List of page ranges (e.g., ["1-5", "6-10", "11"])
    
    Returns:
        List of paths to the split PDF files
    """
    reader = PdfReader(pdf_file)
    total_pages = len(reader.pages)
    output_files = []
    
    for i, page_range in enumerate(page_ranges):
        writer = PdfWriter()
        
        # Parse page range
        pages = parse_page_range(page_range, total_pages)
        
        # Add pages to writer
        for page_num in pages:
            writer.add_page(reader.pages[page_num])
        
        # Generate output filename
        output_filename = generate_unique_filename(f"part_{i+1}.pdf", prefix="split")
        output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
        
        # Write to file
        with open(output_path, "wb") as output_file:
            writer.write(output_file)
        
        output_files.append(output_path)
    
    return output_files


def split_pdf_by_page_count(pdf_file: str, pages_per_split: int) -> List[str]:
    """
    Split PDF into chunks of specified page count.
    
    Args:
        pdf_file: Path to the PDF file to split
        pages_per_split: Number of pages per split file
    
    Returns:
        List of paths to the split PDF files
    """
    reader = PdfReader(pdf_file)
    total_pages = len(reader.pages)
    output_files = []
    
    for i in range(0, total_pages, pages_per_split):
        writer = PdfWriter()
        
        # Add pages for this chunk
        end_page = min(i + pages_per_split, total_pages)
        for page_num in range(i, end_page):
            writer.add_page(reader.pages[page_num])
        
        # Generate output filename
        part_num = (i // pages_per_split) + 1
        output_filename = generate_unique_filename(f"part_{part_num}.pdf", prefix="split")
        output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
        
        # Write to file
        with open(output_path, "wb") as output_file:
            writer.write(output_file)
        
        output_files.append(output_path)
    
    return output_files


def extract_pages(pdf_file: str, page_numbers: List[int]) -> str:
    """
    Extract specific pages from a PDF.
    
    Args:
        pdf_file: Path to the PDF file
        page_numbers: List of page numbers to extract (1-indexed)
    
    Returns:
        Path to the extracted pages PDF
    """
    reader = PdfReader(pdf_file)
    writer = PdfWriter()
    
    for page_num in page_numbers:
        # Convert to 0-indexed
        if 0 < page_num <= len(reader.pages):
            writer.add_page(reader.pages[page_num - 1])
    
    # Generate output filename
    output_filename = generate_unique_filename("extracted.pdf", prefix="extract")
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
    
    # Write to file
    with open(output_path, "wb") as output_file:
        writer.write(output_file)
    
    return output_path


def parse_page_range(page_range: str, total_pages: int) -> List[int]:
    """Parse a page range string into a list of page indices (0-indexed)."""
    pages = []
    parts = page_range.split(",")
    
    for part in parts:
        part = part.strip()
        if "-" in part:
            start, end = part.split("-")
            start = int(start) - 1  # Convert to 0-indexed
            end = int(end) - 1
            pages.extend(range(start, min(end + 1, total_pages)))
        else:
            page = int(part) - 1  # Convert to 0-indexed
            if 0 <= page < total_pages:
                pages.append(page)
    
    return sorted(list(set(pages)))