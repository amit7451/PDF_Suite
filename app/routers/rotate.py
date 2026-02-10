from fastapi import APIRouter, Request, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import os

from app.services.pdf_rotate import rotate_pdf_all_pages, rotate_pdf_page_range
from app.utils.file_utils import save_upload_file, cleanup_file
from app.utils.validation import validate_pdf_file, validate_rotation_angle

router = APIRouter(prefix="/rotate", tags=["rotate"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
async def rotate_page(request: Request):
    """Render the PDF rotate page."""
    return templates.TemplateResponse("rotate.html", {"request": request})


@router.post("/all-pages")
async def rotate_all_pages(
    file: UploadFile = File(...),
    angle: int = Form(...)
):
    """
    Rotate all pages in a PDF.
    
    Args:
        file: PDF file to rotate
        angle: Rotation angle (90, 180, 270)
    
    Returns:
        Download link for the rotated PDF
    """
    validate_rotation_angle(angle)
    
    uploaded_file = None
    
    try:
        # Validate and save uploaded file
        validate_pdf_file(file)
        uploaded_file = await save_upload_file(file)
        
        # Rotate PDF
        output_file = rotate_pdf_all_pages(uploaded_file, angle)
        
        # Clean up uploaded file
        cleanup_file(uploaded_file)
        
        filename = os.path.basename(output_file)
        return {
            "success": True,
            "message": f"PDF rotated {angle}° successfully",
            "download_url": f"/download/{filename}",
            "filename": filename
        }
    
    except Exception as e:
        # Clean up on error
        if uploaded_file:
            cleanup_file(uploaded_file)
        raise HTTPException(status_code=500, detail=f"Error rotating PDF: {str(e)}")


@router.post("/page-range")
async def rotate_page_range_endpoint(
    file: UploadFile = File(...),
    angle: int = Form(...),
    start_page: int = Form(1),
    end_page: int = Form(None)
):
    """
    Rotate a range of pages in a PDF.
    
    Args:
        file: PDF file to rotate
        angle: Rotation angle (90, 180, 270)
        start_page: Starting page number (1-indexed)
        end_page: Ending page number (None for last page)
    
    Returns:
        Download link for the rotated PDF
    """
    validate_rotation_angle(angle)
    
    if start_page < 1:
        raise HTTPException(status_code=400, detail="Start page must be at least 1")
    
    if end_page is not None and end_page < start_page:
        raise HTTPException(status_code=400, detail="End page must be >= start page")
    
    uploaded_file = None
    
    try:
        # Validate and save uploaded file
        validate_pdf_file(file)
        uploaded_file = await save_upload_file(file)
        
        # Rotate PDF
        output_file = rotate_pdf_page_range(uploaded_file, angle, start_page, end_page)
        
        # Clean up uploaded file
        cleanup_file(uploaded_file)
        
        filename = os.path.basename(output_file)
        page_range_text = f"pages {start_page}-{end_page if end_page else 'end'}"
        return {
            "success": True,
            "message": f"Rotated {page_range_text} by {angle}°",
            "download_url": f"/download/{filename}",
            "filename": filename
        }
    
    except Exception as e:
        # Clean up on error
        if uploaded_file:
            cleanup_file(uploaded_file)
        raise HTTPException(status_code=500, detail=f"Error rotating PDF: {str(e)}")