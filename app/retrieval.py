from pathlib import Path

import chromadb

from app.ingestion import load_policy_sections

DB_path = Path("vector_store")

COLLECTION_NAME = "company_policies"

def build_policy_index():
    """
    Load policy sections and store them in ChromaDB for retrieval.
    Each numbered policy secion becomes one searchable record in the database.
    """

    client = chromadb.PersistentClient(
        path=str(DB_path)
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    sections = load_policy_sections("policies")

    if not sections:
        raise ValueError("No policy sections were loaded.")

    ids = []
    documents = []
    metadatas = []

    for item in sections:
        record_id = f"{item['doc_id']}_{item['section']}"

        ids.append(record_id)
        documents.append(item["content"])

        metadatas.append({
            "doc_id": item["doc_id"],
            "section": item["section"],
            "title": item["title"]
        })

        collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas
        )

    print(f"Indexed {collection.count()} policy sections.")

    return collection

def search_policies(question, top_k=3):
    """
    Find the most relevant policy sections for a given question using ChromaDB.
    """
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    client = chromadb.PersistentClient(
        path=str(DB_path)
    )

    collection = client.get_collection(name=COLLECTION_NAME)

    result_count = min(top_k, collection.count())

    results = collection.query(
        query_texts=[question],
        n_results=result_count
    )

    matches = []

    for index in range(len(results["ids"][0])):
        matches.append({
            "doc_id": results["metadatas"][0][index]["doc_id"],
            "section": results["metadatas"][0][index]["section"],
            "title": results["metadatas"][0][index]["title"],
            "content": results["documents"][0][index],
            "distance": results["distances"][0][index]
        })
    
    return matches

if __name__ == "__main__":
    build_policy_index()