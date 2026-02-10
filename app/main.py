from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import os
from pathlib import Path

from app.config import settings
from app.routers import home, merge, split, compress, convert, rotate, extract, protect
from app.utils.file_utils import cleanup_directory

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="A comprehensive PDF manipulation suite"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure directories exist
settings.ensure_directories()

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Include routers
app.include_router(home.router)
app.include_router(merge.router)
app.include_router(split.router)
app.include_router(compress.router)
app.include_router(convert.router)
app.include_router(rotate.router)
app.include_router(extract.router)
app.include_router(protect.router)


@app.get("/download/{filename}")
async def download_file(filename: str):
    """Download a processed file."""
    file_path = os.path.join(settings.OUTPUT_DIR, filename)
    
    if not os.path.exists(file_path):
        return HTMLResponse(content="File not found", status_code=404)
    
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="application/octet-stream"
    )


@app.on_event("startup")
async def startup_event():
    """Run on application startup."""
    print(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    print(f"Server running on {settings.HOST}:{settings.PORT}")
    
    # Clean up old files (older than 24 hours)
    cleanup_directory(settings.UPLOAD_DIR, age_hours=24)
    cleanup_directory(settings.OUTPUT_DIR, age_hours=24)
    cleanup_directory(settings.TEMP_DIR, age_hours=24)


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown."""
    print(f"Shutting down {settings.APP_NAME}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )