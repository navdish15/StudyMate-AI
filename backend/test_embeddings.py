
from embeddings import generate_embedding, generate_embeddings

# Test 1: Generate embedding for one sentence
text = "Cyber crime involves illegal activities using computers and the internet."

embedding = generate_embedding(text)

print("Single embedding generated successfully!")
print("Vector dimensions:", embedding.shape)
print("First 10 values:", embedding[:10])

print("-" * 50)

# Test 2: Generate embeddings for multiple sentences
texts = [
    "What is cyber crime?",
    "Explain crimes committed using computers.",
    "Python is a programming language."
]

embeddings = generate_embeddings(texts)

print("Multiple embeddings generated successfully!")
print("Number of embeddings:", len(embeddings))
print("Dimensions of each embedding:", embeddings.shape)
