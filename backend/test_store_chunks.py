
from vector_store import store_chunks, get_collection_count
from embeddings import generate_embeddings

# Sample document chunks
chunks = [
    {
        "page_number": 1,
        "chunk_number": 1,
        "text": "Cyber crime involves illegal activities using computers and the internet."
    },
    {
        "page_number": 2,
        "chunk_number": 1,
        "text": "Phishing is an online fraud technique used to steal sensitive information."
    }
]

# Generate embeddings
texts = [chunk["text"] for chunk in chunks]
embeddings = generate_embeddings(texts)

# Store chunks in ChromaDB
stored = store_chunks(
    chunks=chunks,
    embeddings=embeddings,
    document_id=999,
    file_name="test_document.pdf"
)

print("Chunks stored successfully:", stored)
print("Total chunks in ChromaDB:", get_collection_count())
