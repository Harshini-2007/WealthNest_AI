
from pathlib import Path
from pypdf import PdfReader

DOCUMENTS_FOLDER = Path(__file__).resolve().parent / "documents"


def load_pdf(pdf_path):

    reader = PdfReader(pdf_path)

    documents = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text()

        if text and text.strip():

            documents.append({
                "text": text.strip(),
                "metadata": {
                    "source": pdf_path.name,
                    "page": page_number
                }
            })

    return documents


def load_documents():

    all_documents = []

    for pdf_path in DOCUMENTS_FOLDER.glob("*.pdf"):

        print(f"\nLoading: {pdf_path.name}")

        documents = load_pdf(pdf_path)

        print("Pages extracted:", len(documents))

        all_documents.extend(documents)

    return all_documents



if __name__ == "__main__":

    documents = load_documents()

    print("Total pages loaded:", len(documents))

    print("\nFirst document:")
    print(documents[0])
