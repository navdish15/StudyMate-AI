
from pdf_extractor import extract_text_from_pdf
from db import get_db_connection


def process_document(document_id, pdf_path):
    """
    Extract text from a PDF and save every page in MySQL.
    """

    pages = extract_text_from_pdf(pdf_path)

    if not pages:
        raise ValueError("No readable text found in this PDF.")

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            for page in pages:
                cursor.execute(
                    """
                    INSERT INTO document_pages
                    (document_id, page_number, extracted_text)
                    VALUES (%s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                    extracted_text = VALUES(extracted_text)
                    """,
                    (
                        document_id,
                        page["page_number"],
                        page["text"]
                    )
                )

        connection.commit()

        return len(pages)

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
