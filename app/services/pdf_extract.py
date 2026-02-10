import os
from typing import Dict, List
from pypdf import PdfReader
import pdfplumber
from app.utils.file_utils import generate_unique_filename
from app.config import settings


def extract_text_simple(pdf_file: str) -> str:
    """
    Extract text from a PDF using pypdf.
    
    Args:
        pdf_file: Path to the PDF file
    
    Returns:
        Extracted text as a string
    """
    reader = PdfReader(pdf_file)
    text = ""
    
    for i, page in enumerate(reader.pages):
        page_text = page.extract_text()
        text += f"\n\n--- Page {i+1} ---\n\n"
        text += page_text
    
    return text


def extract_text_advanced(pdf_file: str) -> str:
    """
    Extract text from a PDF using pdfplumber (better layout preservation).
    
    Args:
        pdf_file: Path to the PDF file
    
    Returns:
        Extracted text as a string
    """
    text = ""
    
    with pdfplumber.open(pdf_file) as pdf:
        for i, page in enumerate(pdf.pages):
            page_text = page.extract_text()
            if page_text:
                text += f"\n\n--- Page {i+1} ---\n\n"
                text += page_text
    
    return text


def extract_text_to_file(pdf_file: str, output_format: str = "txt") -> str:
    """
    Extract text from PDF and save to a file.
    
    Args:
        pdf_file: Path to the PDF file
        output_format: Output format ('txt')
    
    Returns:
        Path to the output file
    """
    # Extract text
    text = extract_text_advanced(pdf_file)
    
    # Generate output filename
    output_filename = generate_unique_filename(f"extracted.{output_format}", prefix="extract")
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
    
    # Save to file
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(text)
    
    return output_path


def extract_text_by_page(pdf_file: str) -> Dict[int, str]:
    """
    Extract text from each page separately.
    
    Args:
        pdf_file: Path to the PDF file
    
    Returns:
        Dictionary mapping page numbers to extracted text
    """
    page_texts = {}
    
    with pdfplumber.open(pdf_file) as pdf:
        for i, page in enumerate(pdf.pages):
            page_num = i + 1
            page_text = page.extract_text()
            page_texts[page_num] = page_text if page_text else ""
    
    return page_texts


def extract_tables(pdf_file: str) -> List[List[List[str]]]:
    """
    Extract tables from a PDF.
    
    Args:
        pdf_file: Path to the PDF file
    
    Returns:
        List of tables (each table is a list of rows, each row is a list of cells)
    """
    all_tables = []
    
    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            if tables:
                all_tables.extend(tables)
    
    return all_tables


def extract_tables_to_csv(pdf_file: str) -> List[str]:
    """
    Extract tables from PDF and save as CSV files.
    
    Args:
        pdf_file: Path to the PDF file
    
    Returns:
        List of paths to CSV files
    """
    import csv
    
    output_files = []
    all_tables = extract_tables(pdf_file)
    
    for i, table in enumerate(all_tables):
        if not table:
            continue
        
        # Generate output filename
        output_filename = generate_unique_filename(f"table_{i+1}.csv", prefix="extract")
        output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
        
        # Write to CSV
        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerows(table)
        
        output_files.append(output_path)
    
    return output_files


def search_text_in_pdf(pdf_file: str, search_term: str, case_sensitive: bool = False) -> Dict[int, List[str]]:
    """
    Search for a term in a PDF and return matching lines by page.
    
    Args:
        pdf_file: Path to the PDF file
        search_term: Term to search for
        case_sensitive: Whether the search should be case-sensitive
    
    Returns:
        Dictionary mapping page numbers to lists of matching lines
    """
    results = {}
    
    if not case_sensitive:
        search_term = search_term.lower()
    
    with pdfplumber.open(pdf_file) as pdf:
        for i, page in enumerate(pdf.pages):
            page_num = i + 1
            page_text = page.extract_text()
            
            if not page_text:
                continue
            
            # Search in each line
            lines = page_text.split('\n')
            matching_lines = []
            
            for line in lines:
                compare_line = line if case_sensitive else line.lower()
                if search_term in compare_line:
                    matching_lines.append(line)
            
            if matching_lines:
                results[page_num] = matching_lines
    
    return results


def get_pdf_metadata(pdf_file: str) -> Dict[str, any]:
    """
    Extract metadata from a PDF.
    
    Args:
        pdf_file: Path to the PDF file
    
    Returns:
        Dictionary containing PDF metadata
    """
    reader = PdfReader(pdf_file)
    
    metadata = {
        "num_pages": len(reader.pages),
        "encrypted": reader.is_encrypted,
    }
    
    # Extract document info
    if reader.metadata:
        info = reader.metadata
        metadata.update({
            "title": info.get("/Title", ""),
            "author": info.get("/Author", ""),
            "subject": info.get("/Subject", ""),
            "creator": info.get("/Creator", ""),
            "producer": info.get("/Producer", ""),
            "creation_date": str(info.get("/CreationDate", "")),
            "modification_date": str(info.get("/ModDate", "")),
        })
    
    return metadata