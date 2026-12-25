
from document_processor import process_document
from index_document import index_document


def process_and_index_document(document_id, pdf_path):
    """
    Automatically extract, store, and index an uploaded PDF.
    """

    print("\nStarting document processing...")

    # Step 1: Extract PDF pages and save them in MySQL
    pages_saved = process_document(
        document_id=document_id,
        pdf_path=pdf_path
    )

    print("Pages saved in MySQL:", pages_saved)

    # Step 2: Generate embeddings and store chunks in ChromaDB
    index_document(document_id)

    print("Document processing pipeline completed!")

    return {
        "document_id": document_id,
        "pages_saved": pages_saved,
        "status": "completed"
    }
