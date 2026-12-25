
def split_text_into_chunks(text, chunk_size=500, overlap=100):
    """
    Split long text into smaller chunks with overlapping content.
    """

    if not text or not text.strip():
        return []

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be non-negative and smaller than chunk size.")

    words = text.split()
    chunks = []

    start = 0

    while start < len(words):
        end = start + chunk_size

        chunk_words = words[start:end]
        chunk_text = " ".join(chunk_words)

        chunks.append(chunk_text)

        if end >= len(words):
            break

        start = end - overlap

    return chunks


def chunk_document_pages(pages, chunk_size=500, overlap=100):
    """
    Split extracted PDF pages into chunks.
    Preserve the original page number for each chunk.
    """

    all_chunks = []

    for page in pages:
        page_chunks = split_text_into_chunks(
            page["text"],
            chunk_size,
            overlap
        )

        for chunk_number, chunk_text in enumerate(page_chunks, start=1):
            all_chunks.append({
                "page_number": page["page_number"],
                "chunk_number": chunk_number,
                "text": chunk_text
            })

    return all_chunks
