
import os
from db import get_db_connection
from document_processor import process_document

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")

connection = get_db_connection()

try:
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT id, file_name, file_path
            FROM documents
            ORDER BY id DESC
            LIMIT 1
            """
        )

        document = cursor.fetchone()

finally:
    connection.close()


if document is None:
    print("No uploaded documents found.")

else:
    document_id = document["id"]
    pdf_path = document["file_path"]

    # Support paths stored as relative or absolute paths
    if not os.path.isabs(pdf_path):
        pdf_path = os.path.join(
            os.path.dirname(__file__),
            pdf_path
        )

    if not os.path.exists(pdf_path):
        pdf_path = os.path.join(
            UPLOAD_FOLDER,
            os.path.basename(pdf_path)
        )

    print("Processing:", document["file_name"])
    print("Document ID:", document_id)

    try:
        total_pages = process_document(document_id, pdf_path)

        print("PDF processing successful!")
        print("Pages saved in MySQL:", total_pages)

    except Exception as error:
        print("Processing failed:", error)
