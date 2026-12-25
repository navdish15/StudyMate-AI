
from sentence_transformers import util
from embeddings import generate_embeddings

# Three example sentences
sentences = [
    "What is cyber crime?",
    "Explain crimes committed using computers.",
    "Python is a programming language."
]

# Generate embeddings
embeddings = generate_embeddings(sentences)

# Calculate cosine similarity
similarity_scores = util.cos_sim(
    embeddings,
    embeddings
)

print("\nSentence Similarity Results")
print("=" * 50)

for i in range(len(sentences)):
    for j in range(i + 1, len(sentences)):
        score = similarity_scores[i][j].item()

        print(f"\nSentence 1: {sentences[i]}")
        print(f"Sentence 2: {sentences[j]}")
        print(f"Similarity Score: {score:.4f}")
