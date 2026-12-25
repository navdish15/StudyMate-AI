
from db import get_db_connection
from text_chunker import chunk_document_pages
from embeddings import generate_embeddings
from vector_store import store_chunks


def index_document(document_id):
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            # Get document information
            cursor.execute(
                """
                SELECT id, file_name
                FROM documents
                WHERE id = %s
                """,
                (document_id,)
            )

            document = cursor.fetchone()

            if not document:
                raise ValueError("Document not found.")

            # Get extracted PDF pages
            cursor.execute(
                """
                SELECT page_number, extracted_text
                FROM document_pages
                WHERE document_id = %s
                ORDER BY page_number
                """,
                (document_id,)
            )

            rows = cursor.fetchall()

        if not rows:
            raise ValueError("No extracted pages found for this document.")

        pages = [
            {
                "page_number": row["page_number"],
                "text": row["extracted_text"]
            }
            for row in rows
        ]

        print("Document:", document["file_name"])
        print("Pages loaded:", len(pages))

        # Split pages into smaller chunks
        chunks = chunk_document_pages(
            pages,
            chunk_size=500,
            overlap=100
        )

        print("Chunks created:", len(chunks))

        # Generate embeddings
        texts = [chunk["text"] for chunk in chunks]
        embeddings = generate_embeddings(texts)

        print("Embeddings generated:", len(embeddings))

        # Store chunks in ChromaDB
        stored = store_chunks(
            chunks=chunks,
            embeddings=embeddings,
            document_id=document_id,
            file_name=document["file_name"]
        )

        print("Chunks stored in ChromaDB:", stored)
        print("Document indexing completed successfully!")

    finally:
        connection.close()


if __name__ == "__main__":
    document_id = int(input("Enter document ID: "))
    index_document(document_id)
