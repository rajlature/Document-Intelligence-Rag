from src.ingestion_pipeline import ingest_document
from src.vector_store import get_collection_count

result = ingest_document("data/sample_documents/employee_handbook.pdf")

print("Document ingestion completed.\n")
for key, value in result.items():
    print(f"{key}: {value}")

print("Total records in database:", get_collection_count())