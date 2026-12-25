
import os
import chromadb

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VECTOR_DB_PATH = os.path.join(BASE_DIR, "vector_db")

client = chromadb.PersistentClient(path=VECTOR_DB_PATH)

collection = client.get_or_create_collection(
    name="studymate_documents",
    metadata={"hnsw:space": "cosine"}
)


def get_collection():
    return collection


def get_collection_count():
    return collection.count()


def store_chunks(chunks, embeddings, document_id, file_name):
    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings must have the same length.")

    if not chunks:
        return 0

    ids = []
    documents = []
    metadatas = []

    for chunk in chunks:
        chunk_id = (
            f"doc_{document_id}_"
            f"page_{chunk['page_number']}_"
            f"chunk_{chunk['chunk_number']}"
        )

        ids.append(chunk_id)
        documents.append(chunk["text"])

        metadatas.append({
            "document_id": int(document_id),
            "file_name": str(file_name),
            "page_number": int(chunk["page_number"]),
            "chunk_number": int(chunk["chunk_number"])
        })

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=[embedding.tolist() for embedding in embeddings],
        metadatas=metadatas
    )

    return len(chunks)


def search_chunks(query_embedding, n_results=3, document_id=None):
    """
    Find relevant document chunks using semantic similarity.
    """
    query_options = {
        "query_embeddings": [query_embedding.tolist()],
        "n_results": min(n_results, collection.count()),
        "include": ["documents", "metadatas", "distances"]
    }

    if document_id is not None:
        query_options["where"] = {
            "document_id": int(document_id)
        }

    if collection.count() == 0:
        return []

    results = collection.query(**query_options)

    matches = []

    for index in range(len(results["ids"][0])):
        matches.append({
            "text": results["documents"][0][index],
            "metadata": results["metadatas"][0][index],
            "distance": results["distances"][0][index]
        })

    return matches
