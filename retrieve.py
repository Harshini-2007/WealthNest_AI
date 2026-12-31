
from sentence_transformers import SentenceTransformer, CrossEncoder
import chromadb

# 1. Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# 2. Load reranker model
reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

# 3. Connect to ChromaDB
client = chromadb.PersistentClient(
    path="chroma_db"
)

collection = client.get_collection(
    name="wealthnest_general_knowledge"
)


# 4. Retrieve and rerank documents
def retrieve_documents(query, n_results=3):

    # First retrieve 10 possible passages
    results = collection.query(
        query_embeddings=[
            model.encode(query).tolist()
        ],
        n_results=10
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    # Compare question with every retrieved passage
    pairs = [
        [query, document]
        for document in documents
    ]

    scores = reranker.predict(pairs)

    # Combine passage and reranker score
    ranked_results = []

    for document, metadata, score in zip(
        documents, metadatas, scores
    ):

        ranked_results.append({
            "document": document,
            "metadata": metadata,
            "score": float(score)
        })

    # Highest reranker score first
    ranked_results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    # 5. Remove duplicate chunks from the same source and page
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

    # Return the best unique results
    return unique_results[:n_results]


# 6. Main program
if __name__ == "__main__":

    question = input("\nAsk WealthNest: ")

    results = retrieve_documents(question)

    for i, result in enumerate(results, start=1):

        print(f"\n--- Result {i} ---")

        print("Document:")
        print(result["document"])

        print("Metadata:")
        print(result["metadata"])

        print("Reranker score:")
        print(result["score"])
