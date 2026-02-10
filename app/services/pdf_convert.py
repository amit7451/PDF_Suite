import os
from typing import List
from PIL import Image
from pdf2image import convert_from_path
from pypdf import PdfWriter, PdfReader
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from docx import Document
from docx.shared import Inches
from app.utils.file_utils import generate_unique_filename
from app.config import settings


def pdf_to_images(pdf_file: str, output_format: str = "jpg", dpi: int = 200) -> List[str]:
    """
    Convert PDF pages to images.
    
    Args:
        pdf_file: Path to the PDF file
        output_format: Output image format ('jpg' or 'png')
        dpi: Resolution for the images
    
    Returns:
        List of paths to the generated images
    """
    # Convert PDF to images
    images = convert_from_path(pdf_file, dpi=dpi)
    
    output_files = []
    for i, image in enumerate(images):
        # Generate output filename
        output_filename = generate_unique_filename(
            f"page_{i+1}.{output_format}", 
            prefix="pdf2img"
        )
        output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
        
        # Save image
        if output_format.lower() == "jpg":
            # Convert RGBA to RGB for JPEG
            if image.mode == 'RGBA':
                image = image.convert('RGB')
            image.save(output_path, "JPEG", quality=95)
        else:
            image.save(output_path, "PNG")
        
        output_files.append(output_path)
    
    return output_files


def images_to_pdf(image_files: List[str], output_filename: str = None) -> str:
    """
    Convert images to a PDF.
    
    Args:
        image_files: List of paths to image files
        output_filename: Optional custom output filename
    
    Returns:
        Path to the generated PDF
    """
    # Open all images
    images = [Image.open(img_file) for img_file in image_files]
    
    # Convert RGBA to RGB if needed
    images = [img.convert('RGB') if img.mode == 'RGBA' else img for img in images]
    
    # Generate output path
    if output_filename is None:
        output_filename = generate_unique_filename("converted.pdf", prefix="img2pdf")
    
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
    
    # Save as PDF
    if images:
        images[0].save(
            output_path, 
            "PDF", 
            resolution=100.0, 
            save_all=True, 
            append_images=images[1:] if len(images) > 1 else []
        )
    
    return output_path


def pdf_to_word_basic(pdf_file: str) -> str:
    """
    Convert PDF to Word document (basic text extraction).
    Note: This is a simple conversion that extracts text.
    For better formatting, consider using commercial tools.
    
    Args:
        pdf_file: Path to the PDF file
    
    Returns:
        Path to the generated Word document
    """
    # Read PDF
    reader = PdfReader(pdf_file)
    
    # Create Word document
    doc = Document()
    doc.add_heading('PDF Conversion', 0)
    
    # Extract text from each page
    for i, page in enumerate(reader.pages):
        doc.add_heading(f'Page {i+1}', level=1)
        text = page.extract_text()
        doc.add_paragraph(text)
        
        # Add page break except for last page
        if i < len(reader.pages) - 1:
            doc.add_page_break()
    
    # Generate output filename
    output_filename = generate_unique_filename("converted.docx", prefix="pdf2word")
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
    
    # Save document
    doc.save(output_path)
    
    return output_path


def word_to_pdf_basic(docx_file: str) -> str:
    """
    Convert Word document to PDF (basic conversion).
    Note: This creates a simple PDF from the text content.
    For better formatting, consider using LibreOffice or similar tools.
    
    Args:
        docx_file: Path to the Word document
    
    Returns:
        Path to the generated PDF
    """
    # Read Word document
    doc = Document(docx_file)
    
    # Generate output filename
    output_filename = generate_unique_filename("converted.pdf", prefix="word2pdf")
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
    
    # Create PDF
    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter
    
    y_position = height - 50
    line_height = 15
    
    for paragraph in doc.paragraphs:
        text = paragraph.text
        if text.strip():
            # Simple word wrapping
            words = text.split()
            line = ""
            for word in words:
                test_line = line + " " + word if line else word
                if len(test_line) * 6 < width - 100:  # Simple width estimate
                    line = test_line
                else:
                    c.drawString(50, y_position, line)
                    y_position -= line_height
                    line = word
                    
                    # New page if needed
                    if y_position < 50:
                        c.showPage()
                        y_position = height - 50
            
            if line:
                c.drawString(50, y_position, line)
                y_position -= line_height * 1.5
                
                # New page if needed
                if y_position < 50:
                    c.showPage()
                    y_position = height - 50
    
    c.save()
    
    return output_path