#!/usr/bin/env python3
"""
Simple test script to verify PDF Suite installation
"""

import sys
import importlib

def check_import(module_name):
    """Check if a module can be imported"""
    try:
        importlib.import_module(module_name)
        print(f"✓ {module_name}")
        return True
    except ImportError:
        print(f"✗ {module_name} - NOT FOUND")
        return False

def main():
    print("🔍 Checking PDF Suite Dependencies...\n")
    
    required_modules = [
        "fastapi",
        "uvicorn",
        "pypdf",
        "pdfplumber",
        "PIL",  # Pillow
        "pdf2image",
        "reportlab",
        "docx",  # python-docx
        "pydantic",
        "jinja2",
    ]
    
    results = []
    for module in required_modules:
        results.append(check_import(module))
    
    print("\n" + "="*50)
    if all(results):
        print("✅ All dependencies are installed!")
        print("\nYou can start the application with:")
        print("  python -m uvicorn app.main:app --reload")
        return 0
    else:
        print("❌ Some dependencies are missing!")
        print("\nPlease install them with:")
        print("  pip install -r requirements.txt")
        return 1

if __name__ == "__main__":
    sys.exit(main())