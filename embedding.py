
from sentence_transformers import SentenceTransformer
from chunking import create_chunks
model = SentenceTransformer("all-MiniLM-L6-v2")
def generate_embeddings():

    # Get all chunks from our PDF
    chunks = create_chunks()

    # Extract only the text from each chunk
    texts = [chunk["text"] for chunk in chunks]

    # Generate embeddings
    embeddings = model.encode(
        texts,
        show_progress_bar=True
    )

    return chunks, embeddings


if __name__ == "__main__":

    chunks, embeddings = generate_embeddings()

    print("\nTotal chunks:", len(chunks))
    print("Embedding dimensions:", embeddings.shape)