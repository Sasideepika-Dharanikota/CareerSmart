from app import extract_file_text, extract_pdf_text
import os

# Get first uploaded PDF
uploads = "uploads"
files = os.listdir(uploads)
pdf_file = [f for f in files if f.endswith('.pdf')][0]
file_path = os.path.join(uploads, pdf_file)

print(f"Testing file: {pdf_file}")
print(f"Full path: {file_path}")
print(f"File exists: {os.path.exists(file_path)}")
print(f"File size: {os.path.getsize(file_path)} bytes")

print("\n--- Testing extract_pdf_text ---")
text1 = extract_pdf_text(file_path)
print(f"extract_pdf_text length: {len(text1)}")
print(f"First 200 chars: {text1[:200] if text1 else 'EMPTY'}")

print("\n--- Testing extract_file_text ---")
text2 = extract_file_text(file_path, pdf_file)
print(f"extract_file_text length: {len(text2)}")
print(f"First 200 chars: {text2[:200] if text2 else 'EMPTY'}")
