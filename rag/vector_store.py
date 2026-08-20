"""
RAG Engine — builds and queries ChromaDB vector store
from the IT knowledge base documents.
"""

import os
import chromadb
from chromadb.utils import embedding_functions
from typing import List, Dict, Any
from data.knowledge_base import IT_DOCUMENTS


class ITKnowledgeBase:
    """
    Manages the vector store for IT knowledge base documents.
    Supports semantic search to retrieve relevant KB articles
    for a given user query.
    """

    def __init__(self, persist_directory: str = "./chroma_db"):
        self.persist_directory = persist_directory
        self.collection_name = "it_knowledge_base"

        # Use OpenAI embeddings for high-quality semantic search
        self.embedding_fn = embedding_functions.OpenAIEmbeddingFunction(
            api_key=os.environ.get("OPENAI_API_KEY"),
            model_name="text-embedding-3-small"
        )

        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collection = self._get_or_create_collection()

    def _get_or_create_collection(self):
        """Get existing collection or create and populate it."""
        existing = [c.name for c in self.client.list_collections()]

        if self.collection_name in existing:
            print(f"[RAG] Loading existing collection: {self.collection_name}")
            return self.client.get_collection(
                name=self.collection_name,
                embedding_function=self.embedding_fn
            )

        print(f"[RAG] Creating new collection and ingesting {len(IT_DOCUMENTS)} documents...")
        collection = self.client.create_collection(
            name=self.collection_name,
            embedding_function=self.embedding_fn,
            metadata={"hnsw:space": "cosine"}
        )
        self._ingest_documents(collection)
        return collection

    def _ingest_documents(self, collection):
        """Chunk and ingest all KB documents into the vector store."""
        documents, metadatas, ids = [], [], []

        for doc in IT_DOCUMENTS:
            # Split content into smaller chunks for better retrieval
            chunks = self._chunk_text(doc["content"], chunk_size=400, overlap=50)
            for i, chunk in enumerate(chunks):
                chunk_id = f"{doc['id']}_chunk_{i}"
                documents.append(chunk)
                metadatas.append({
                    "doc_id": doc["id"],
                    "title": doc["title"],
                    "category": doc["category"],
                    "tags": ", ".join(doc["tags"]),
                    "chunk_index": i
                })
                ids.append(chunk_id)

        collection.add(documents=documents, metadatas=metadatas, ids=ids)
        print(f"[RAG] Ingested {len(documents)} chunks from {len(IT_DOCUMENTS)} documents.")

    def _chunk_text(self, text: str, chunk_size: int = 400, overlap: int = 50) -> List[str]:
        """Split text into overlapping chunks."""
        words = text.split()
        chunks = []
        start = 0
        while start < len(words):
            end = min(start + chunk_size, len(words))
            chunk = " ".join(words[start:end])
            chunks.append(chunk)
            if end == len(words):
                break
            start += chunk_size - overlap
        return chunks

    def search(self, query: str, n_results: int = 4) -> List[Dict[str, Any]]:
        """
        Semantic search over the knowledge base.
        Returns top-n relevant chunks with metadata.
        """
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results,
            include=["documents", "metadatas", "distances"]
        )

        hits = []
        seen_docs = set()

        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0]
        ):
            doc_id = meta["doc_id"]
            relevance_score = round(1 - dist, 3)  # cosine similarity

            # Deduplicate by doc — keep best chunk per doc
            if doc_id not in seen_docs:
                seen_docs.add(doc_id)
                hits.append({
                    "doc_id": doc_id,
                    "title": meta["title"],
                    "category": meta["category"],
                    "tags": meta["tags"],
                    "content": doc,
                    "relevance_score": relevance_score
                })

        return sorted(hits, key=lambda x: x["relevance_score"], reverse=True)

    def get_full_document(self, doc_id: str) -> Dict[str, Any]:
        """Retrieve full document by ID."""
        for doc in IT_DOCUMENTS:
            if doc["id"] == doc_id:
                return doc
        return {}

    def reset(self):
        """Delete and recreate the collection (useful for re-ingestion)."""
        self.client.delete_collection(self.collection_name)
        self.collection = self._get_or_create_collection()
        print("[RAG] Collection reset and re-ingested.")
