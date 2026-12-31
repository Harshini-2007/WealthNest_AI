import chromadb
from embedding import generate_embeddings
# Create a persistent ChromaDB database
client = chromadb.PersistentClient(
    path="chroma_db"
)

# Create or access our collection
collection = client.get_or_create_collection(
    name="wealthnest_general_knowledge"
)

print("ChromaDB connected!")
print("Current documents:", collection.count()) 

def store_embeddings():

    # Generate chunks and embeddings
    chunks, embeddings = generate_embeddings()

    # Extract text and metadata
    documents = [chunk["text"] for chunk in chunks]
    metadatas = [chunk["metadata"] for chunk in chunks]

    # Generate unique IDs
    ids = [
    f"{chunk['metadata']['source']}_{chunk['metadata']['page']}_{i}"
    for i, chunk in enumerate(chunks)
    ]
    

    # Store everything in ChromaDB
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings.tolist(),
        metadatas=metadatas
    )

    print("Total records stored:", collection.count()) 

if __name__ == "__main__":

     store_embeddings()