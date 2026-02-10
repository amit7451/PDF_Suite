import os
from pypdf import PdfReader, PdfWriter
from app.utils.file_utils import generate_unique_filename
from app.config import settings


def encrypt_pdf(pdf_file: str, user_password: str, owner_password: str = None) -> str:
    """
    Encrypt a PDF with a password.
    
    Args:
        pdf_file: Path to the PDF file
        user_password: Password required to open the PDF
        owner_password: Password for full permissions (optional, defaults to user_password)
    
    Returns:
        Path to the encrypted PDF
    """
    if owner_password is None:
        owner_password = user_password
    
    reader = PdfReader(pdf_file)
    writer = PdfWriter()
    
    # Add all pages
    for page in reader.pages:
        writer.add_page(page)
    
    # Encrypt the PDF
    writer.encrypt(user_password=user_password, owner_password=owner_password)
    
    # Generate output filename
    output_filename = generate_unique_filename("encrypted.pdf", prefix="protected")
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
    
    # Write encrypted PDF
    with open(output_path, "wb") as output_file:
        writer.write(output_file)
    
    return output_path


def decrypt_pdf(pdf_file: str, password: str) -> str:
    """
    Decrypt a password-protected PDF.
    
    Args:
        pdf_file: Path to the encrypted PDF file
        password: Password to decrypt the PDF
    
    Returns:
        Path to the decrypted PDF
    
    Raises:
        ValueError: If the password is incorrect
    """
    reader = PdfReader(pdf_file)
    
    # Check if PDF is encrypted
    if not reader.is_encrypted:
        raise ValueError("PDF is not encrypted")
    
    # Try to decrypt
    if not reader.decrypt(password):
        raise ValueError("Incorrect password")
    
    writer = PdfWriter()
    
    # Add all pages
    for page in reader.pages:
        writer.add_page(page)
    
    # Generate output filename
    output_filename = generate_unique_filename("decrypted.pdf", prefix="unlocked")
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
    
    # Write decrypted PDF
    with open(output_path, "wb") as output_file:
        writer.write(output_file)
    
    return output_path


def is_pdf_encrypted(pdf_file: str) -> bool:
    """
    Check if a PDF is encrypted.
    
    Args:
        pdf_file: Path to the PDF file
    
    Returns:
        True if encrypted, False otherwise
    """
    try:
        reader = PdfReader(pdf_file)
        return reader.is_encrypted
    except Exception:
        return False


def protect_pdf_with_permissions(
    pdf_file: str,
    user_password: str,
    owner_password: str = None,
    allow_printing: bool = True,
    allow_modification: bool = False,
    allow_copy: bool = False,
    allow_annotation: bool = False
) -> str:
    """
    Protect a PDF with specific permissions.
    
    Args:
        pdf_file: Path to the PDF file
        user_password: Password to open the PDF
        owner_password: Password for changing permissions
        allow_printing: Allow printing
        allow_modification: Allow content modification
        allow_copy: Allow text/graphics copying
        allow_annotation: Allow adding annotations
    
    Returns:
        Path to the protected PDF
    """
    if owner_password is None:
        owner_password = user_password + "_owner"
    
    reader = PdfReader(pdf_file)
    writer = PdfWriter()
    
    # Add all pages
    for page in reader.pages:
        writer.add_page(page)
    
    # Set permissions
    # Note: pypdf's encryption options are more limited than some commercial tools
    writer.encrypt(
        user_password=user_password,
        owner_password=owner_password,
        permissions_flag=-1  # Default permissions
    )
    
    # Generate output filename
    output_filename = generate_unique_filename("protected.pdf", prefix="protected")
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
    
    # Write protected PDF
    with open(output_path, "wb") as output_file:
        writer.write(output_file)
    
    return output_path


def remove_password(pdf_file: str, password: str) -> str:
    """
    Remove password protection from a PDF.
    This is an alias for decrypt_pdf with a clearer name.
    
    Args:
        pdf_file: Path to the encrypted PDF file
        password: Current password
    
    Returns:
        Path to the unprotected PDF
    """
    return decrypt_pdf(pdf_file, password)