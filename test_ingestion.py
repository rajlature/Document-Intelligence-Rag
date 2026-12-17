
from src.document_loader import load_pdf

pdf_path = "data/sample_documents/employee_handbook.pdf"

documents = load_pdf(pdf_path)

print(f"Total pages extracted: {len(documents)}")

for document in documents:
    print("\n--------------------------")
    print("Source:", document["metadata"]["source"])
    print("Page:", document["metadata"]["page"])
    print("Text:", document["text"][:300])
