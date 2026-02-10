from fastapi import APIRouter, Request, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import os

from app.services.pdf_compress import compress_pdf, get_compression_stats
from app.utils.file_utils import save_upload_file, cleanup_file
from app.utils.validation import validate_pdf_file

router = APIRouter(prefix="/compress", tags=["compress"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
async def compress_page(request: Request):
    """Render the PDF compress page."""
    return templates.TemplateResponse("compress.html", {"request": request})


@router.post("/upload")
async def compress_pdf_endpoint(
    file: UploadFile = File(...),
    compression_level: str = Form("medium")
):
    """
    Compress a PDF file.
    
    Args:
        file: PDF file to compress
        compression_level: Compression level ('low', 'medium', 'high')
    
    Returns:
        Download link and compression statistics
    """
    if compression_level not in ["low", "medium", "high"]:
        raise HTTPException(status_code=400, detail="Invalid compression level")
    
    uploaded_file = None
    
    try:
        # Validate and save uploaded file
        validate_pdf_file(file)
        uploaded_file = await save_upload_file(file)
        
        # Compress PDF
        output_file = compress_pdf(uploaded_file, compression_level)
        
        # Get compression statistics
        stats = get_compression_stats(uploaded_file, output_file)
        
        # Clean up uploaded file
        cleanup_file(uploaded_file)
        
        filename = os.path.basename(output_file)
        return {
            "success": True,
            "message": f"PDF compressed successfully ({stats['reduction_percent']}% reduction)",
            "download_url": f"/download/{filename}",
            "filename": filename,
            "stats": stats
        }
    
    except Exception as e:
        # Clean up on error
        if uploaded_file:
            cleanup_file(uploaded_file)
        raise HTTPException(status_code=500, detail=f"Error compressing PDF: {str(e)}")