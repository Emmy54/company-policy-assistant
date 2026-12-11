
from pathlib import Path
import re

import chromadb

from app.ingestion import load_policy_sections


DB_path = Path("vector_store")
COLLECTION_NAME = "company_policies"


def build_policy_index():
    """
    Load policy sections and store them in ChromaDB.
    Each numbered policy section becomes one searchable record.
    """

    client = chromadb.PersistentClient(path=str(DB_path))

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

    # Upsert once, after collecting all sections.
    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas
    )

    print(f"Indexed {collection.count()} policy sections.")

    return collection


def tokenize(text):
    """
    Extract useful words and normalize simple plurals.
    This helps match 'gift' with 'gifts', for example.
    """

    stop_words = {
        "a", "an", "and", "are", "as", "at", "be", "can",
        "do", "does", "for", "from", "how", "i", "in",
        "is", "it", "may", "me", "must", "of", "on",
        "or", "the", "to", "what", "when", "which",
        "who", "with", "would", "you", "your"
    }

    words = re.findall(r"[a-z0-9]+", text.lower())

    normalized_words = set()

    for word in words:
        if len(word) > 4 and word.endswith("ies"):
            word = word[:-3] + "y"
        elif len(word) > 3 and word.endswith("s"):
            word = word[:-1]

        if word not in stop_words:
            normalized_words.add(word)

    return normalized_words


def keyword_search(question, sections):
    """
    Rank policy sections according to keyword overlap.
    """

    question_words = tokenize(question)
    ranked_sections = []

    for section in sections:
        searchable_text = (
            section["title"] + " " + section["content"]
        )

        section_words = tokenize(searchable_text)

        matching_words = question_words.intersection(section_words)

        score = len(matching_words)

        if score > 0:
            ranked_sections.append({
                **section,
                "keyword_score": score
            })

    ranked_sections.sort(
        key=lambda item: item["keyword_score"],
        reverse=True
    )

    return ranked_sections


def search_policies(question, top_k=3):
    """
    Hybrid retrieval:
    1. Semantic search through ChromaDB.
    2. Keyword search through policy sections.
    3. Reciprocal Rank Fusion combines both rankings.
    """

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    client = chromadb.PersistentClient(path=str(DB_path))

    collection = client.get_collection(name=COLLECTION_NAME)

    if collection.count() == 0:
        raise ValueError("Policy index is empty.")

    sections = load_policy_sections("policies")

    # 1. Semantic retrieval
    semantic_count = min(max(top_k * 2, 10), collection.count())

    results = collection.query(
        query_texts=[question],
        n_results=semantic_count
    )

    semantic_matches = []

    for index in range(len(results["ids"][0])):
        semantic_matches.append({
            "doc_id": results["metadatas"][0][index]["doc_id"],
            "section": str(results["metadatas"][0][index]["section"]),
            "title": results["metadatas"][0][index]["title"],
            "content": results["documents"][0][index],
            "distance": results["distances"][0][index]
        })

    # 2. Keyword retrieval
    keyword_matches = keyword_search(question, sections)

    # 3. Reciprocal Rank Fusion
    combined = {}
    rrf_constant = 60

    for rank, item in enumerate(semantic_matches, start=1):
        key = f"{item['doc_id']}#{item['section']}"

        combined[key] = {
            **item,
            "rrf_score": 1 / (rrf_constant + rank)
        }

    for rank, item in enumerate(keyword_matches, start=1):
        key = f"{item['doc_id']}#{item['section']}"

        if key in combined:
            combined[key]["rrf_score"] += (
                1 / (rrf_constant + rank)
            )
            combined[key]["keyword_score"] = item["keyword_score"]
        else:
            combined[key] = {
                **item,
                "section": str(item["section"]),
                "distance": None,
                "rrf_score": 1 / (rrf_constant + rank)
            }

    ranked_results = sorted(
        combined.values(),
        key=lambda item: item["rrf_score"],
        reverse=True
    )

    return ranked_results[:top_k]


if __name__ == "__main__":
    build_policy_index()
