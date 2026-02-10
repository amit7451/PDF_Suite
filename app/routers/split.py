from fastapi import APIRouter, Request, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import os
import zipfile

from app.services.pdf_split import split_pdf_all_pages, split_pdf_by_page_count, extract_pages
from app.utils.file_utils import save_upload_file, cleanup_file, generate_unique_filename
from app.utils.validation import validate_pdf_file
from app.config import settings

router = APIRouter(prefix="/split", tags=["split"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
async def split_page(request: Request):
    """Render the PDF split page."""
    return templates.TemplateResponse("split.html", {"request": request})


@router.post("/all-pages")
async def split_all_pages(file: UploadFile = File(...)):
    """
    Split PDF into individual pages.
    
    Args:
        file: PDF file to split
    
    Returns:
        Download link for the zip file containing all pages
    """
    uploaded_file = None
    output_files = []
    
    try:
        # Validate and save uploaded file
        validate_pdf_file(file)
        uploaded_file = await save_upload_file(file)
        
        # Split PDF
        output_files = split_pdf_all_pages(uploaded_file)
        
        # Create ZIP file
        zip_filename = generate_unique_filename("split_pages.zip", prefix="split")
        zip_path = os.path.join(settings.OUTPUT_DIR, zip_filename)
        
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            for output_file in output_files:
                zipf.write(output_file, os.path.basename(output_file))
        
        # Clean up individual files
        for output_file in output_files:
            cleanup_file(output_file)
        
        # Clean up uploaded file
        cleanup_file(uploaded_file)
        
        return {
            "success": True,
            "message": f"PDF split into {len(output_files)} pages",
            "download_url": f"/download/{zip_filename}",
            "filename": zip_filename
        }
    
    except Exception as e:
        # Clean up on error
        if uploaded_file:
            cleanup_file(uploaded_file)
        for output_file in output_files:
            cleanup_file(output_file)
        raise HTTPException(status_code=500, detail=f"Error splitting PDF: {str(e)}")


@router.post("/by-count")
async def split_by_count(file: UploadFile = File(...), pages_per_split: int = Form(...)):
    """
    Split PDF into chunks of specified page count.
    
    Args:
        file: PDF file to split
        pages_per_split: Number of pages per split file
    
    Returns:
        Download link for the zip file containing split PDFs
    """
    if pages_per_split < 1:
        raise HTTPException(status_code=400, detail="Pages per split must be at least 1")
    
    uploaded_file = None
    output_files = []
    
    try:
        # Validate and save uploaded file
        validate_pdf_file(file)
        uploaded_file = await save_upload_file(file)
        
        # Split PDF
        output_files = split_pdf_by_page_count(uploaded_file, pages_per_split)
        
        # Create ZIP file
        zip_filename = generate_unique_filename("split_parts.zip", prefix="split")
        zip_path = os.path.join(settings.OUTPUT_DIR, zip_filename)
        
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            for output_file in output_files:
                zipf.write(output_file, os.path.basename(output_file))
        
        # Clean up individual files
        for output_file in output_files:
            cleanup_file(output_file)
        
        # Clean up uploaded file
        cleanup_file(uploaded_file)
        
        return {
            "success": True,
            "message": f"PDF split into {len(output_files)} parts",
            "download_url": f"/download/{zip_filename}",
            "filename": zip_filename
        }
    
    except Exception as e:
        # Clean up on error
        if uploaded_file:
            cleanup_file(uploaded_file)
        for output_file in output_files:
            cleanup_file(output_file)
        raise HTTPException(status_code=500, detail=f"Error splitting PDF: {str(e)}")


@router.post("/extract-pages")
async def extract_specific_pages(file: UploadFile = File(...), page_numbers: str = Form(...)):
    """
    Extract specific pages from PDF.
    
    Args:
        file: PDF file
        page_numbers: Comma-separated page numbers (e.g., "1,3,5-7")
    
    Returns:
        Download link for the extracted pages PDF
    """
    uploaded_file = None
    
    try:
        # Validate and save uploaded file
        validate_pdf_file(file)
        uploaded_file = await save_upload_file(file)
        
        # Parse page numbers
        pages = []
        for part in page_numbers.split(','):
            part = part.strip()
            if '-' in part:
                start, end = map(int, part.split('-'))
                pages.extend(range(start, end + 1))
            else:
                pages.append(int(part))
        
        # Extract pages
        output_file = extract_pages(uploaded_file, pages)
        
        # Clean up uploaded file
        cleanup_file(uploaded_file)
        
        filename = os.path.basename(output_file)
        return {
            "success": True,
            "message": f"Extracted {len(pages)} pages",
            "download_url": f"/download/{filename}",
            "filename": filename
        }
    
    except Exception as e:
        # Clean up on error
        if uploaded_file:
            cleanup_file(uploaded_file)
        raise HTTPException(status_code=500, detail=f"Error extracting pages: {str(e)}")