
from embeddings import generate_embedding
from vector_store import search_chunks

question = input("Ask a question about your PDF: ")

question_embedding = generate_embedding(question)

results = search_chunks(
    query_embedding=question_embedding,
    n_results=3,
    document_id=2
)

print("\nRelevant information from your PDF:\n")

if not results:
    print("No relevant information found.")
else:
    for index, result in enumerate(results, start=1):
        print(f"Result {index}")
        print("File:", result["metadata"]["file_name"])
        print("Page:", result["metadata"]["page_number"])
        print("Content:", result["text"])
        print("Distance:", round(result["distance"], 4))
        print("-" * 60)
