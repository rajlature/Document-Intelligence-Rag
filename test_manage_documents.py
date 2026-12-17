from src.vector_store import delete_document, list_documents

print("Indexed documents:")
for source, chunks in list_documents().items():
    print(f"  {source}: {chunks} chunks")

# To delete something, put its exact name here, run again, then set it back to None
TO_DELETE = None   # e.g. "employee_handbook.pdf"

if TO_DELETE:
    removed = delete_document(TO_DELETE)
    print(f"\nDeleted {removed} chunks from {TO_DELETE}")
    print("\nNow indexed:")
    for source, chunks in list_documents().items():
        print(f"  {source}: {chunks} chunks")