from fastapi import APIRouter, Request, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import os

from app.services.pdf_protect import encrypt_pdf, decrypt_pdf, is_pdf_encrypted
from app.utils.file_utils import save_upload_file, cleanup_file
from app.utils.validation import validate_pdf_file

router = APIRouter(prefix="/protect", tags=["protect"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
async def protect_page(request: Request):
    """Render the PDF protect page."""
    return templates.TemplateResponse("result.html", {
        "request": request,
        "title": "Protect PDF",
        "content": """
        <div class="container">
            <h2>Protect / Unlock PDF</h2>
            <p>Choose an option below:</p>
            <ul>
                <li><a href="#encrypt">Encrypt PDF with password</a></li>
                <li><a href="#decrypt">Remove password protection</a></li>
            </ul>
        </div>
        """
    })


@router.post("/encrypt")
async def encrypt_pdf_endpoint(
    file: UploadFile = File(...),
    password: str = Form(...)
):
    """
    Encrypt a PDF with a password.
    
    Args:
        file: PDF file to encrypt
        password: Password to protect the PDF
    
    Returns:
        Download link for the encrypted PDF
    """
    if not password or len(password) < 4:
        raise HTTPException(status_code=400, detail="Password must be at least 4 characters")
    
    uploaded_file = None
    
    try:
        # Validate and save uploaded file
        validate_pdf_file(file)
        uploaded_file = await save_upload_file(file)
        
        # Check if already encrypted
        if is_pdf_encrypted(uploaded_file):
            cleanup_file(uploaded_file)
            raise HTTPException(status_code=400, detail="PDF is already encrypted")
        
        # Encrypt PDF
        output_file = encrypt_pdf(uploaded_file, password)
        
        # Clean up uploaded file
        cleanup_file(uploaded_file)
        
        filename = os.path.basename(output_file)
        return {
            "success": True,
            "message": "PDF encrypted successfully",
            "download_url": f"/download/{filename}",
            "filename": filename
        }
    
    except HTTPException:
        raise
    except Exception as e:
        # Clean up on error
        if uploaded_file:
            cleanup_file(uploaded_file)
        raise HTTPException(status_code=500, detail=f"Error encrypting PDF: {str(e)}")


@router.post("/decrypt")
async def decrypt_pdf_endpoint(
    file: UploadFile = File(...),
    password: str = Form(...)
):
    """
    Decrypt a password-protected PDF.
    
    Args:
        file: Encrypted PDF file
        password: Password to decrypt the PDF
    
    Returns:
        Download link for the decrypted PDF
    """
    if not password:
        raise HTTPException(status_code=400, detail="Password is required")
    
    uploaded_file = None
    
    try:
        # Validate and save uploaded file
        validate_pdf_file(file)
        uploaded_file = await save_upload_file(file)
        
        # Check if encrypted
        if not is_pdf_encrypted(uploaded_file):
            cleanup_file(uploaded_file)
            raise HTTPException(status_code=400, detail="PDF is not encrypted")
        
        # Decrypt PDF
        try:
            output_file = decrypt_pdf(uploaded_file, password)
        except ValueError as e:
            cleanup_file(uploaded_file)
            raise HTTPException(status_code=400, detail=str(e))
        
        # Clean up uploaded file
        cleanup_file(uploaded_file)
        
        filename = os.path.basename(output_file)
        return {
            "success": True,
            "message": "PDF decrypted successfully",
            "download_url": f"/download/{filename}",
            "filename": filename
        }
    
    except HTTPException:
        raise
    except Exception as e:
        # Clean up on error
        if uploaded_file:
            cleanup_file(uploaded_file)
        raise HTTPException(status_code=500, detail=f"Error decrypting PDF: {str(e)}")


@router.post("/check-encryption")
async def check_encryption_endpoint(file: UploadFile = File(...)):
    """
    Check if a PDF is encrypted.
    
    Args:
        file: PDF file to check
    
    Returns:
        Encryption status
    """
    uploaded_file = None
    
    try:
        # Validate and save uploaded file
        validate_pdf_file(file)
        uploaded_file = await save_upload_file(file)
        
        # Check encryption
        encrypted = is_pdf_encrypted(uploaded_file)
        
        # Clean up uploaded file
        cleanup_file(uploaded_file)
        
        return {
            "success": True,
            "encrypted": encrypted,
            "message": "PDF is encrypted" if encrypted else "PDF is not encrypted"
        }
    
    except Exception as e:
        # Clean up on error
        if uploaded_file:
            cleanup_file(uploaded_file)
        raise HTTPException(status_code=500, detail=f"Error checking PDF: {str(e)}")