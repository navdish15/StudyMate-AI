
import os
from pdf_extractor import extract_text_from_pdf

# Find the uploads folder
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")

# Get the first PDF file
pdf_files = [
    file for file in os.listdir(UPLOAD_FOLDER)
    if file.lower().endswith(".pdf")
]

if not pdf_files:
    print("No PDF files found in uploads folder.")

else:
    pdf_path = os.path.join(UPLOAD_FOLDER, pdf_files[0])

    print("Testing PDF:", pdf_files[0])
    print("-" * 50)

    pages = extract_text_from_pdf(pdf_path)

    print("Total pages extracted:", len(pages))

    for page in pages:
        print(f"\nPage {page['page_number']}:")
        print(page["text"][:500])
        print("-" * 50)
