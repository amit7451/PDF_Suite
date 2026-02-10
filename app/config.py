from pydantic_settings import BaseSettings
from pathlib import Path
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    APP_NAME: str = "PDF Suite"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # File Upload
    MAX_UPLOAD_SIZE: int = 50  # MB
    ALLOWED_EXTENSIONS: str = "pdf,jpg,jpeg,png,docx"
    
    # Storage Paths
    UPLOAD_DIR: str = "./storage/uploads"
    OUTPUT_DIR: str = "./storage/output"
    TEMP_DIR: str = "./storage/temp"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-this-in-production"
    
    class Config:
        env_file = ".env"
        case_sensitive = True
    
    @property
    def allowed_extensions_list(self) -> List[str]:
        """Get allowed extensions as a list."""
        return [ext.strip() for ext in self.ALLOWED_EXTENSIONS.split(",")]
    
    @property
    def max_upload_bytes(self) -> int:
        """Get max upload size in bytes."""
        return self.MAX_UPLOAD_SIZE * 1024 * 1024
    
    def ensure_directories(self):
        """Create storage directories if they don't exist."""
        for directory in [self.UPLOAD_DIR, self.OUTPUT_DIR, self.TEMP_DIR]:
            Path(directory).mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()