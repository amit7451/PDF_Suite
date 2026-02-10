
from fastapi import APIRouter, Request, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.templating import Jinja2Templates
import os

from app.services.pdf_extract import extract_text_to_file, get_pdf_metadata
from app.utils.file_utils import save_upload_file, cleanup_file
from app.utils.validation import validate_pdf_file

router = APIRouter(prefix="/extract", tags=["extract"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
async def extract_page(request: Request):
    """Render the PDF extract page."""
    return templates.TemplateResponse("extract.html", {"request": request})


@router.post("/text")
async def extract_text_endpoint(file: UploadFile = File(...)):
    """
    Extract text from a PDF.
    
    Args:
        file: PDF file to extract text from
    
    Returns:
        Download link for the text file
    """
    uploaded_file = None
    
    try:
        # Validate and save uploaded file
        validate_pdf_file(file)
        uploaded_file = await save_upload_file(file)
        
        # Extract text
        output_file = extract_text_to_file(uploaded_file)
        
        # Clean up uploaded file
        cleanup_file(uploaded_file)
        
        filename = os.path.basename(output_file)
        return {
            "success": True,
            "message": "Text extracted successfully",
            "download_url": f"/download/{filename}",
            "filename": filename
        }
    
    except Exception as e:
        # Clean up on error
        if uploaded_file:
            cleanup_file(uploaded_file)
        raise HTTPException(status_code=500, detail=f"Error extracting text: {str(e)}")


@router.post("/metadata")
async def extract_metadata_endpoint(file: UploadFile = File(...)):
    """
    Extract metadata from a PDF.
    
    Args:
        file: PDF file to extract metadata from
    
    Returns:
        PDF metadata information
    """
    uploaded_file = None
    
    try:
        # Validate and save uploaded file
        validate_pdf_file(file)
        uploaded_file = await save_upload_file(file)
        
        # Extract metadata
        metadata = get_pdf_metadata(uploaded_file)
        
        # Clean up uploaded file
        cleanup_file(uploaded_file)
        
        return {
            "success": True,
            "message": "Metadata extracted successfully",
            "metadata": metadata
        }
    
    except Exception as e:
        # Clean up on error
        if uploaded_file:
            cleanup_file(uploaded_file)
        raise HTTPException(status_code=500, detail=f"Error extracting metadata: {str(e)}")