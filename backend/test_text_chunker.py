
from db import get_db_connection
from text_chunker import chunk_document_pages


# Fetch extracted PDF pages from MySQL
connection = get_db_connection()

try:
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT page_number, extracted_text
            FROM document_pages
            WHERE document_id = 2
            ORDER BY page_number
            """
        )

        rows = cursor.fetchall()

finally:
    connection.close()


# Prepare pages for chunking
pages = [
    {
        "page_number": row["page_number"],
        "text": row["extracted_text"]
    }
    for row in rows
]


if not pages:
    print("No extracted PDF pages found.")

else:
    # Create text chunks
    chunks = chunk_document_pages(
        pages,
        chunk_size=500,
        overlap=100
    )

    print("Total PDF pages:", len(pages))
    print("Total chunks created:", len(chunks))
    print("-" * 50)

    # Display the first three chunks
    for chunk in chunks[:3]:
        print("Page:", chunk["page_number"])
        print("Chunk:", chunk["chunk_number"])
        print("Text preview:", chunk["text"][:300])
        print("-" * 50)
