
import chromadb
from pathlib import Path
from sentence_transformers import SentenceTransformer, CrossEncoder

from chunking import create_chunks

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "chroma_db"

COLLECTION_NAME = "wealthnest_general_knowledge"

# ==========================================
# 2. LOAD MODELS
# ==========================================

model = SentenceTransformer("all-MiniLM-L6-v2")

reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)

# ==========================================
# 3. CONNECT TO CHROMADB
# ==========================================

client = chromadb.PersistentClient(
    path=str(DB_PATH)
)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME
)

# ==========================================
# 4. INITIALIZE KNOWLEDGE BASE
# ==========================================

def initialize_knowledge_base():

    # Do not index again if documents already exist
    if collection.count() > 0:
        print("Knowledge base already exists:",
              collection.count(), "chunks")
        return

    print("Building WealthNest knowledge base...")

    chunks = create_chunks()

    if not chunks:
        raise RuntimeError(
            "No PDF documents found. "
            "Check the documents folder on GitHub."
        )

    documents = [
        chunk["text"] for chunk in chunks
    ]

    metadatas = [
        chunk["metadata"] for chunk in chunks
    ]

    ids = [
        f"{chunk['metadata']['source']}_{chunk['metadata']['page']}_{i}"
        for i, chunk in enumerate(chunks)
    ]

    embeddings = model.encode(
        documents,
        show_progress_bar=False,
        batch_size=32
    )

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings.tolist(),
        metadatas=metadatas
    )

    print(
        "Knowledge base initialized:",
        collection.count(),
        "chunks"
    )


# Initialize before retrieval
initialize_knowledge_base()

# ==========================================
# 5. RETRIEVE AND RERANK
# ==========================================

def retrieve_documents(query, n_results=3):

    total_documents = collection.count()

    if total_documents == 0:
        return []

    results = collection.query(
        query_embeddings=[
            model.encode(query).tolist()
        ],
        n_results=min(10, total_documents)
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    if not documents:
        return []

    pairs = [
        [query, document]
        for document in documents
    ]

    scores = reranker.predict(pairs)

    ranked_results = []

    for document, metadata, score in zip(
        documents, metadatas, scores
    ):

        ranked_results.append({
            "document": document,
            "metadata": metadata,
            "score": float(score)
        })

    ranked_results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    unique_results = []
    seen = set()

    for item in ranked_results:

        key = (
            item["metadata"]["source"],
            item["metadata"]["page"],
            item["document"]
        )

        if key not in seen:
            seen.add(key)
            unique_results.append(item)

    return unique_results[:n_results]


# ==========================================
# 6. LOCAL TEST
# ==========================================

if __name__ == "__main__":

    question = input("\nAsk WealthNest: ")

    results = retrieve_documents(question)

    for i, result in enumerate(results, start=1):

        print(f"\n--- Result {i} ---")
        print("Document:", result["document"])
        print("Metadata:", result["metadata"])
        print("Reranker score:", result["score"])
