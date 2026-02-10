from fastapi import APIRouter, Request, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from typing import List
import os
import zipfile

from app.services.pdf_convert import pdf_to_images, images_to_pdf, pdf_to_word_basic
from app.utils.file_utils import save_upload_file, cleanup_file, generate_unique_filename
from app.utils.validation import validate_pdf_file, validate_image_file
from app.config import settings

router = APIRouter(prefix="/convert", tags=["convert"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
async def convert_page(request: Request):
    """Render the PDF convert page."""
    return templates.TemplateResponse("convert.html", {"request": request})


@router.post("/pdf-to-images")
async def pdf_to_images_endpoint(
    file: UploadFile = File(...),
    output_format: str = Form("jpg"),
    dpi: int = Form(200)
):
    """
    Convert PDF to images.
    
    Args:
        file: PDF file to convert
        output_format: Output format ('jpg' or 'png')
        dpi: Resolution for images
    
    Returns:
        Download link for zip file containing images
    """
    if output_format not in ["jpg", "png"]:
        raise HTTPException(status_code=400, detail="Invalid output format. Use 'jpg' or 'png'")
    
    if dpi < 72 or dpi > 600:
        raise HTTPException(status_code=400, detail="DPI must be between 72 and 600")
    
    uploaded_file = None
    output_files = []
    
    try:
        # Validate and save uploaded file
        validate_pdf_file(file)
        uploaded_file = await save_upload_file(file)
        
        # Convert to images
        output_files = pdf_to_images(uploaded_file, output_format, dpi)
        
        # Create ZIP file
        zip_filename = generate_unique_filename(f"images.zip", prefix="pdf2img")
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
            "message": f"PDF converted to {len(output_files)} {output_format.upper()} images",
            "download_url": f"/download/{zip_filename}",
            "filename": zip_filename
        }
    
    except Exception as e:
        # Clean up on error
        if uploaded_file:
            cleanup_file(uploaded_file)
        for output_file in output_files:
            cleanup_file(output_file)
        raise HTTPException(status_code=500, detail=f"Error converting PDF: {str(e)}")


@router.post("/images-to-pdf")
async def images_to_pdf_endpoint(files: List[UploadFile] = File(...)):
    """
    Convert images to PDF.
    
    Args:
        files: List of image files to convert
    
    Returns:
        Download link for the generated PDF
    """
    if len(files) < 1:
        raise HTTPException(status_code=400, detail="Please upload at least one image")
    
    uploaded_files = []
    
    try:
        # Validate and save uploaded files
        for file in files:
            validate_image_file(file)
            file_path = await save_upload_file(file)
            uploaded_files.append(file_path)
        
        # Convert to PDF
        output_file = images_to_pdf(uploaded_files)
        
        # Clean up uploaded files
        for file_path in uploaded_files:
            cleanup_file(file_path)
        
        filename = os.path.basename(output_file)
        return {
            "success": True,
            "message": f"{len(uploaded_files)} images converted to PDF",
            "download_url": f"/download/{filename}",
            "filename": filename
        }
    
    except Exception as e:
        # Clean up on error
        for file_path in uploaded_files:
            cleanup_file(file_path)
        raise HTTPException(status_code=500, detail=f"Error converting images: {str(e)}")


@router.post("/pdf-to-word")
async def pdf_to_word_endpoint(file: UploadFile = File(...)):
    """
    Convert PDF to Word document (basic).
    
    Args:
        file: PDF file to convert
    
    Returns:
        Download link for the Word document
    """
    uploaded_file = None
    
    try:
        # Validate and save uploaded file
        validate_pdf_file(file)
        uploaded_file = await save_upload_file(file)
        
        # Convert to Word
        output_file = pdf_to_word_basic(uploaded_file)
        
        # Clean up uploaded file
        cleanup_file(uploaded_file)
        
        filename = os.path.basename(output_file)
        return {
            "success": True,
            "message": "PDF converted to Word document",
            "download_url": f"/download/{filename}",
            "filename": filename
        }
    
    except Exception as e:
        # Clean up on error
        if uploaded_file:
            cleanup_file(uploaded_file)
        raise HTTPException(status_code=500, detail=f"Error converting PDF: {str(e)}")