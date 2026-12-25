
import os
from vector_store import get_collection, get_collection_count, VECTOR_DB_PATH

# Get the StudyMate collection
collection = get_collection()

print("ChromaDB connection successful!")
print("Collection name:", collection.name)
print("Stored chunks:", get_collection_count())
print("Database location:", VECTOR_DB_PATH)

# Check whether the database folder exists
if os.path.exists(VECTOR_DB_PATH):
    print("Vector database folder created successfully!")
else:
    print("Vector database folder not found.")
