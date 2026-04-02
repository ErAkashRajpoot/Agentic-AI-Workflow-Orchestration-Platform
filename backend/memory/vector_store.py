"""
vector_store.py
----------------
ChromaDB wrapper for persistent vector storage.

- Stores embeddings of agent outputs for later retrieval (RAG)
- Uses sentence-transformers for embedding (runs on CPU, ~80MB model)
- Persistent: data survives restarts (stored in ./chroma_db/)
- No server needed — runs embedded
"""

import os
import chromadb
from chromadb.config import Settings

from utils.logger import log_info, log_error

# Default storage path
CHROMA_DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "chroma_db")


class VectorStore:
    """
    ChromaDB vector store for agent memory.
    Stores text chunks with embeddings for semantic retrieval.
    """

    def __init__(self, collection_name: str = "agent_memory", persist_dir: str = None):
        persist_dir = persist_dir or CHROMA_DB_PATH

        self.client = chromadb.PersistentClient(
            path=persist_dir,
            settings=Settings(anonymized_telemetry=False),
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},  # cosine similarity
        )

        log_info(f"[VectorStore] Initialized: collection='{collection_name}', "
                 f"docs={self.collection.count()}, path='{persist_dir}'")

    def add(self, text: str, metadata: dict = None, doc_id: str = None) -> str:
        """
        Add a text document to the store.
        Returns the document ID.
        """
        import uuid
        doc_id = doc_id or str(uuid.uuid4())

        self.collection.add(
            documents=[text],
            metadatas=[metadata or {}],
            ids=[doc_id],
        )

        log_info(f"[VectorStore] Added doc {doc_id[:8]}... ({len(text)} chars)")
        return doc_id

    def add_many(self, texts: list[str], metadatas: list[dict] = None) -> list[str]:
        """Add multiple documents at once."""
        import uuid
        ids = [str(uuid.uuid4()) for _ in texts]

        self.collection.add(
            documents=texts,
            metadatas=metadatas or [{} for _ in texts],
            ids=ids,
        )

        log_info(f"[VectorStore] Added {len(texts)} documents")
        return ids

    def query(self, query_text: str, top_k: int = 3) -> list[dict]:
        """
        Search for similar documents by semantic similarity.
        Returns list of {text, metadata, distance} dicts.
        """
        if self.collection.count() == 0:
            return []

        results = self.collection.query(
            query_texts=[query_text],
            n_results=min(top_k, self.collection.count()),
        )

        docs = []
        for i in range(len(results["documents"][0])):
            docs.append({
                "text": results["documents"][0][i],
                "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                "distance": results["distances"][0][i] if results["distances"] else None,
                "id": results["ids"][0][i],
            })

        log_info(f"[VectorStore] Query '{query_text[:50]}...' → {len(docs)} results")
        return docs

    def count(self) -> int:
        """Return total document count."""
        return self.collection.count()

    def clear(self):
        """Delete all documents in the collection."""
        if self.collection.count() > 0:
            all_ids = self.collection.get()["ids"]
            if all_ids:
                self.collection.delete(ids=all_ids)
        log_info("[VectorStore] Cleared all documents")

    def delete(self, doc_id: str):
        """Delete a specific document."""
        self.collection.delete(ids=[doc_id])
        log_info(f"[VectorStore] Deleted doc {doc_id[:8]}...")
