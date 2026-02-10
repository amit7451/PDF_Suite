from fastapi import APIRouter, Request, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates
from typing import List
import os

from app.services.pdf_merge import merge_pdfs
from app.utils.file_utils import save_upload_file, cleanup_file
from app.utils.validation import validate_pdf_file

router = APIRouter(prefix="/merge", tags=["merge"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
async def merge_page(request: Request):
    """Render the PDF merge page."""
    return templates.TemplateResponse("merge.html", {"request": request})


@router.post("/upload")
async def merge_pdfs_endpoint(files: List[UploadFile] = File(...)):
    """
    Merge multiple PDF files into one.
    
    Args:
        files: List of PDF files to merge
    
    Returns:
        Download link for the merged PDF
    """
    if len(files) < 2:
        raise HTTPException(status_code=400, detail="Please upload at least 2 PDF files to merge")
    
    uploaded_files = []
    
    try:
        # Validate and save uploaded files
        for file in files:
            validate_pdf_file(file)
            file_path = await save_upload_file(file)
            uploaded_files.append(file_path)
        
        # Merge PDFs
        output_file = merge_pdfs(uploaded_files)
        
        # Clean up uploaded files
        for file_path in uploaded_files:
            cleanup_file(file_path)
        
        # Return success response with download link
        filename = os.path.basename(output_file)
        return {
            "success": True,
            "message": "PDFs merged successfully",
            "download_url": f"/download/{filename}",
            "filename": filename
        }
    
    except Exception as e:
        # Clean up files on error
        for file_path in uploaded_files:
            cleanup_file(file_path)
        raise HTTPException(status_code=500, detail=f"Error merging PDFs: {str(e)}")