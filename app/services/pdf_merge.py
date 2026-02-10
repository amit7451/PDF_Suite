import os
from typing import List
from pypdf import PdfWriter, PdfReader
from app.utils.file_utils import generate_unique_filename
from app.config import settings


def merge_pdfs(pdf_files: List[str], output_filename: str = None) -> str:
    """
    Merge multiple PDF files into a single PDF.
    
    Args:
        pdf_files: List of paths to PDF files to merge
        output_filename: Optional custom output filename
    
    Returns:
        Path to the merged PDF file
    """
    writer = PdfWriter()
    
    # Add all pages from each PDF
    for pdf_file in pdf_files:
        reader = PdfReader(pdf_file)
        for page in reader.pages:
            writer.add_page(page)
    
    # Generate output path
    if output_filename is None:
        output_filename = generate_unique_filename("merged.pdf", prefix="merged")
    
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
    
    # Write merged PDF
    with open(output_path, "wb") as output_file:
        writer.write(output_file)
    
    return output_path


def merge_pdfs_with_page_ranges(pdf_files: List[str], page_ranges: List[str] = None, 
                                  output_filename: str = None) -> str:
    """
    Merge PDFs with specific page ranges.
    
    Args:
        pdf_files: List of paths to PDF files
        page_ranges: List of page ranges for each PDF (e.g., ["1-3", "all", "2,4,6"])
        output_filename: Optional custom output filename
    
    Returns:
        Path to the merged PDF file
    """
    writer = PdfWriter()
    
    for i, pdf_file in enumerate(pdf_files):
        reader = PdfReader(pdf_file)
        total_pages = len(reader.pages)
        
        # Determine which pages to include
        if page_ranges and i < len(page_ranges) and page_ranges[i] != "all":
            pages_to_add = parse_page_range(page_ranges[i], total_pages)
        else:
            pages_to_add = range(total_pages)
        
        # Add selected pages
        for page_num in pages_to_add:
            writer.add_page(reader.pages[page_num])
    
    # Generate output path
    if output_filename is None:
        output_filename = generate_unique_filename("merged.pdf", prefix="merged")
    
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
    
    # Write merged PDF
    with open(output_path, "wb") as output_file:
        writer.write(output_file)
    
    return output_path


def parse_page_range(page_range: str, total_pages: int) -> List[int]:
    """
    Parse a page range string into a list of page indices.
    Examples: "1-3" -> [0, 1, 2], "1,3,5" -> [0, 2, 4]
    """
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