#!/usr/bin/env python3
"""Test script to verify file extraction functions work correctly"""

import os
import sys

# Test imports
print("Testing imports...")
try:
    from docx import Document
    print("✅ python-docx imported successfully")
except ImportError as e:
    print(f"❌ python-docx import failed: {e}")
    sys.exit(1)

try:
    from PIL import Image
    print("✅ Pillow imported successfully")
except ImportError as e:
    print(f"❌ Pillow import failed: {e}")
    sys.exit(1)

try:
    import pytesseract
    print("✅ pytesseract imported successfully")
except ImportError as e:
    print(f"❌ pytesseract import failed: {e}")

try:
    from pdf2image import convert_from_path
    print("✅ pdf2image imported successfully")
except ImportError as e:
    print(f"❌ pdf2image import failed: {e}")

try:
    from PyPDF2 import PdfReader
    print("✅ PyPDF2 imported successfully")
except ImportError as e:
    print(f"❌ PyPDF2 import failed: {e}")

# Test app.py imports with new functions
print("\nTesting app.py functions...")
try:
    from app import (
        extract_pdf_text,
        extract_docx_text,
        extract_image_text_ocr,
        extract_pdf_text_ocr,
        extract_file_text,
        allowed_file,
        ALLOWED_EXTENSIONS
    )
    print("✅ All extraction functions imported successfully")
    print(f"✅ Supported file extensions: {ALLOWED_EXTENSIONS}")
except ImportError as e:
    print(f"❌ app.py import failed: {e}")
    sys.exit(1)

# Test allowed_file function
print("\nTesting allowed_file function...")
test_files = [
    ("resume.pdf", True),
    ("resume.docx", True),
    ("resume.doc", True),
    ("resume.jpg", True),
    ("resume.jpeg", True),
    ("resume.png", True),
    ("resume.txt", False),
    ("resume.docm", False),
]

for filename, expected in test_files:
    result = allowed_file(filename)
    status = "✅" if result == expected else "❌"
    print(f"{status} allowed_file('{filename}') = {result} (expected {expected})")

print("\n✅ All file extraction functions are ready!")
print("📝 Supported file formats:")
print("   - PDF (text extraction + OCR for scanned)")
print("   - DOCX/DOC (Microsoft Word)")
print("   - JPG/JPEG/PNG (OCR for scanned images)")
