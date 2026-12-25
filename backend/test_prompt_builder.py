
from embeddings import generate_embedding
from vector_store import search_chunks
from prompt_builder import build_rag_prompt

# Student question
question = "What are cyber crimes and what are their types?"

# Generate question embedding
question_embedding = generate_embedding(question)

# Retrieve relevant chunks from the actual PDF
retrieved_chunks = search_chunks(
    query_embedding=question_embedding,
    n_results=3,
    document_id=2
)

# Build the RAG prompt
prompt = build_rag_prompt(
    question=question,
    retrieved_chunks=retrieved_chunks
)

# Display the prompt
print("\n========== STUDYMATE AI PROMPT ==========\n")
print(prompt)
print("\n========== END OF PROMPT ==========")
