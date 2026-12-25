
from embeddings import generate_embedding
from vector_store import search_chunks
from answer_generator import generate_answer

# Ask a question
question = "What are cyber crimes and what are their types?"

# Convert question into embedding
question_embedding = generate_embedding(question)

# Retrieve relevant PDF content
retrieved_chunks = search_chunks(
    query_embedding=question_embedding,
    n_results=3,
    document_id=2
)

# Generate an answer
result = generate_answer(
    question=question,
    retrieved_chunks=retrieved_chunks
)

# Display answer
print("\n========== STUDYMATE AI ANSWER ==========\n")
print(result["answer"])

# Display citations
print("\n========== SOURCES ==========\n")

for source in result["sources"]:
    print(
        f"File: {source['file_name']} | "
        f"Page: {source['page_number']}"
    )

print("\n=========================================")
