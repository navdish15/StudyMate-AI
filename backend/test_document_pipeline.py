
from document_pipeline import process_and_index_document
import os

document_id = 2

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

pdf_path = os.path.join(
    BASE_DIR,
    "uploads",
    "8a34d1cc58934a74b8b42cc01156833f_cyber_laws.pdf"
)

result = process_and_index_document(
    document_id=document_id,
    pdf_path=pdf_path
)

print("\n========== PIPELINE RESULT ==========")
print(result)
print("=====================================")
