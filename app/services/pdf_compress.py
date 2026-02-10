import os
from pypdf import PdfReader, PdfWriter
from app.utils.file_utils import generate_unique_filename
from app.config import settings


def compress_pdf(pdf_file: str, compression_level: str = "medium") -> str:
    """
    Compress a PDF file by removing duplicate objects and compressing content.
    
    Args:
        pdf_file: Path to the PDF file to compress
        compression_level: Compression level ('low', 'medium', 'high')
    
    Returns:
        Path to the compressed PDF file
    """
    reader = PdfReader(pdf_file)
    writer = PdfWriter()
    
    # Add all pages
    for page in reader.pages:
        writer.add_page(page)
    
    # Apply compression based on level
    if compression_level in ["medium", "high"]:
        # Compress content streams
        for page in writer.pages:
            page.compress_content_streams()
    
    # Generate output filename
    output_filename = generate_unique_filename("compressed.pdf", prefix="compressed")
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
    
    # Write compressed PDF
    with open(output_path, "wb") as output_file:
        writer.write(output_file)
    
    return output_path


def compress_pdf_images(pdf_file: str, quality: int = 75) -> str:
    """
    Compress PDF by reducing image quality.
    Note: This is a basic implementation. For better compression,
    consider using tools like Ghostscript or pdf2ps.
    
    Args:
        pdf_file: Path to the PDF file
        quality: Image quality (0-100)
    
    Returns:
        Path to the compressed PDF
    """
    # For now, use the basic compress_pdf method
    # In production, you'd want to use Ghostscript or similar
    return compress_pdf(pdf_file, compression_level="high")


def optimize_pdf(pdf_file: str) -> str:
    """
    Optimize PDF by removing unused objects and compressing streams.
    
    Args:
        pdf_file: Path to the PDF file
    
    Returns:
        Path to the optimized PDF
    """
    reader = PdfReader(pdf_file)
    writer = PdfWriter()
    
    # Add all pages with compression
    for page in reader.pages:
        page.compress_content_streams()
        writer.add_page(page)
    
    # Remove unused objects (done automatically by PdfWriter)
    
    # Generate output filename
    output_filename = generate_unique_filename("optimized.pdf", prefix="optimized")
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
    
    # Write optimized PDF
    with open(output_path, "wb") as output_file:
        writer.write(output_file)
    
    return output_path


def get_compression_stats(original_file: str, compressed_file: str) -> dict:
    """
    Get compression statistics.
    
    Args:
        original_file: Path to original PDF
        compressed_file: Path to compressed PDF
    
    Returns:
        Dictionary with compression stats
    """
    original_size = os.path.getsize(original_file)
    compressed_size = os.path.getsize(compressed_file)
    
    reduction = original_size - compressed_size
    reduction_percent = (reduction / original_size * 100) if original_size > 0 else 0
    
    return {
        "original_size": original_size,
        "compressed_size": compressed_size,
        "size_reduction": reduction,
        "reduction_percent": round(reduction_percent, 2),
        "original_size_mb": round(original_size / (1024 * 1024), 2),
        "compressed_size_mb": round(compressed_size / (1024 * 1024), 2)
    }