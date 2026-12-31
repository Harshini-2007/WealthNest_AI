from langchain_text_splitters import RecursiveCharacterTextSplitter
from ingest import load_documents


text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=120,
    separators=["\n\n", "\n", " ", ""]
)


def create_chunks():

    documents = load_documents()

    all_chunks = []

    for document in documents:

        text = document["text"]
        metadata = document["metadata"]

        chunks = text_splitter.split_text(text)

        for chunk in chunks:

            all_chunks.append({
                "text": chunk,
                "metadata": metadata
            })

    return all_chunks


if __name__ == "__main__":

    chunks = create_chunks()

    print("Total chunks created:", len(chunks))

    for i, chunk in enumerate(chunks[:5], start=1):

        print(f"\n--- Chunk {i} ---")
        print("Characters:", len(chunk["text"]))
        print("Metadata:", chunk["metadata"])
        print(chunk["text"])