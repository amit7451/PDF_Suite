# PDF Suite 📄

A comprehensive web-based PDF manipulation tool similar to ilovepdf.com. Built with FastAPI, this application provides a clean, user-friendly interface for all your PDF needs.

## ✨ Features

- **✔ Merge PDFs** - Combine multiple PDF files into one
- **✔ Split PDFs** - Split into individual pages or by page count
- **✔ Compress PDFs** - Reduce file size with customizable compression levels
- **✔ PDF → JPG/PNG** - Convert PDF pages to images
- **✔ JPG/PNG → PDF** - Combine images into a PDF
- **✔ PDF → Word** - Basic text extraction to Word document
- **✔ Extract Text** - Extract text content from PDFs
- **✔ Rotate PDF** - Rotate pages by 90°, 180°, or 270°
- **✔ Protect/Unlock PDF** - Add password protection or remove it

## 🚀 Quick Start

### Using Docker (Recommended)

1. **Clone and navigate to the project:**
```bash
cd pdf_suite
```

2. **Build and run with Docker Compose:**
```bash
docker-compose up --build
```

3. **Access the application:**
Open your browser and go to `http://localhost:8000`

### Manual Installation

1. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

2. **Install system dependencies (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install poppler-utils
```

3. **Create storage directories:**
```bash
mkdir -p storage/uploads storage/output storage/temp
```

4. **Run the application:**
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

5. **Access the application:**
Open your browser and go to `http://localhost:8000`

## 📁 Project Structure

```
pdf_suite/
│
├── app/
│   ├── main.py                 # FastAPI application entry
│   ├── config.py               # Configuration settings
│   │
│   ├── routers/                # API endpoints
│   │   ├── home.py
│   │   ├── merge.py
│   │   ├── split.py
│   │   ├── compress.py
│   │   ├── convert.py
│   │   ├── rotate.py
│   │   ├── extract.py
│   │   └── protect.py
│   │
│   ├── services/               # Business logic
│   │   ├── pdf_merge.py
│   │   ├── pdf_split.py
│   │   ├── pdf_compress.py
│   │   ├── pdf_convert.py
│   │   ├── pdf_rotate.py
│   │   ├── pdf_extract.py
│   │   └── pdf_protect.py
│   │
│   ├── templates/              # HTML templates
│   │   ├── base.html
│   │   ├── home.html
│   │   ├── merge.html
│   │   ├── split.html
│   │   ├── compress.html
│   │   ├── convert.html
│   │   ├── rotate.html
│   │   ├── extract.html
│   │   └── result.html
│   │
│   ├── static/                 # Static files (CSS, JS)
│   │   ├── css/
│   │   └── js/
│   │
│   └── utils/                  # Utility functions
│       ├── file_utils.py
│       ├── pdf_utils.py
│       └── validation.py
│
├── storage/                    # File storage
│   ├── uploads/                # Uploaded files
│   ├── output/                 # Processed files
│   └── temp/                   # Temporary files
│
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Docker configuration
├── docker-compose.yml          # Docker Compose configuration
├── .env                        # Environment variables
└── README.md                   # This file
```

## 🔧 Configuration

Edit the `.env` file to customize settings:

```env
# Application Settings
APP_NAME="PDF Suite"
DEBUG=True
HOST=0.0.0.0
PORT=8000

# File Upload Settings
MAX_UPLOAD_SIZE=50              # MB
ALLOWED_EXTENSIONS=pdf,jpg,jpeg,png,docx

# Storage Paths
UPLOAD_DIR=./storage/uploads
OUTPUT_DIR=./storage/output
TEMP_DIR=./storage/temp
```

## 📋 API Endpoints

### Merge PDFs
- `POST /merge/upload` - Upload multiple PDFs to merge

### Split PDFs
- `POST /split/all-pages` - Split into individual pages
- `POST /split/by-count` - Split by page count
- `POST /split/extract-pages` - Extract specific pages

### Compress PDF
- `POST /compress/upload` - Compress a PDF

### Convert
- `POST /convert/pdf-to-images` - Convert PDF to images
- `POST /convert/images-to-pdf` - Convert images to PDF
- `POST /convert/pdf-to-word` - Convert PDF to Word

### Rotate PDF
- `POST /rotate/all-pages` - Rotate all pages
- `POST /rotate/page-range` - Rotate specific page range

### Extract
- `POST /extract/text` - Extract text from PDF
- `POST /extract/metadata` - Extract PDF metadata

### Protect
- `POST /protect/encrypt` - Encrypt PDF with password
- `POST /protect/decrypt` - Remove password protection
- `POST /protect/check-encryption` - Check if PDF is encrypted

## 🛠️ Technologies Used

- **FastAPI** - Modern web framework
- **pypdf** - PDF manipulation
- **pdfplumber** - Text and table extraction
- **Pillow** - Image processing
- **pdf2image** - PDF to image conversion
- **python-docx** - Word document creation
- **reportlab** - PDF creation
- **Docker** - Containerization

## 📝 Usage Examples

### Merge PDFs via API

```python
import requests

files = [
    ('files', open('file1.pdf', 'rb')),
    ('files', open('file2.pdf', 'rb')),
]

response = requests.post('http://localhost:8000/merge/upload', files=files)
print(response.json())
```

### Compress PDF via API

```python
import requests

files = {'file': open('large.pdf', 'rb')}
data = {'compression_level': 'high'}

response = requests.post('http://localhost:8000/compress/upload', files=files, data=data)
print(response.json())
```

## 🔒 Security Notes

- Files are automatically cleaned up after 24 hours
- Each uploaded file gets a unique name to prevent conflicts
- Password-protected PDFs are handled securely
- No files are stored permanently without explicit configuration

## 🐛 Troubleshooting

### Issue: "poppler-utils not found"
**Solution:** Install poppler-utils:
```bash
# Ubuntu/Debian
sudo apt-get install poppler-utils

# macOS
brew install poppler

# Windows
# Download from: https://github.com/oschwartz10612/poppler-windows/releases/
```

### Issue: "Permission denied" on storage directories
**Solution:** Create directories with proper permissions:
```bash
mkdir -p storage/{uploads,output,temp}
chmod -R 755 storage
```

### Issue: Large files timing out
**Solution:** Increase timeouts in `.env`:
```env
MAX_UPLOAD_SIZE=100  # Increase from 50MB
```

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Support

For issues and questions, please create an issue in the repository.

---

**Made with ❤️ using FastAPI and Python**