
from embeddings import generate_embedding
from vector_store import search_chunks

# Student's question
question = "How do criminals steal personal information online?"

# Convert the question into an embedding
question_embedding = generate_embedding(question)

# Search ChromaDB
results = search_chunks(
    query_embedding=question_embedding,
    n_results=2
)

print("\nStudent Question:", question)
print("\nRelevant Document Chunks:\n")

for result in results:
    print("File:", result["metadata"]["file_name"])
    print("Page:", result["metadata"]["page_number"])
    print("Text:", result["text"])
    print("Distance:", round(result["distance"], 4))
    print("-" * 60)
