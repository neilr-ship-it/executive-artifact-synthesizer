import chromadb

def initialize_chromadb():
    """
    Initialize ChromaDB client and create/get collection.
    Returns: ChromaDB collection
    """
    client = chromadb.PersistentClient(path="./chroma_db")
    
    # Create or get collection (without automatic embeddings)
    collection = client.get_or_create_collection(
        name="artifacts"
    )
    
    return collection

def add_document_to_db(collection, chunks, metadata, file_name):
    """
    Add document chunks to ChromaDB.
    """
    # Create unique IDs for each chunk
    ids = [f"{file_name}_chunk_{i}" for i in range(len(chunks))]
    
    # Create metadata for each chunk
    metadatas = []
    for i in range(len(chunks)):
        chunk_metadata = metadata.copy()
        chunk_metadata["file_name"] = file_name
        chunk_metadata["chunk_index"] = str(i)
        metadatas.append(chunk_metadata)
    
    # Add to collection (ChromaDB will auto-generate embeddings)
    collection.add(
        documents=chunks,
        metadatas=metadatas,
        ids=ids
    )
    
    return len(chunks)