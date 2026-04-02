"""
memory_manager.py
------------------
High-level memory manager for the agentic system.

Provides:
- store_agent_output(): Save agent results for future retrieval
- recall(): Retrieve relevant past knowledge for a given query
- get_session_memory(): Get all outputs from current session
- clear_session(): Clear current session memory

Used by the orchestrator to give agents access to past results.
"""

from typing import Optional
from datetime import datetime

from memory.vector_store import VectorStore
from utils.logger import log_info


class MemoryManager:
    """
    Manages short-term (session) and long-term (persistent) memory.

    - Session memory: outputs from the current execution flow
    - Long-term memory: persisted in ChromaDB across sessions
    """

    def __init__(self):
        self.vector_store = VectorStore(collection_name="agent_memory")
        self.session_memory: list[dict] = []  # current session outputs

    def store_agent_output(
        self,
        agent_name: str,
        task_description: str,
        output: str,
        session_id: str = None,
    ) -> str:
        """
        Store an agent's output in both session and long-term memory.
        Returns the document ID in the vector store.
        """
        # Session memory (in-memory, cleared per run)
        entry = {
            "agent": agent_name,
            "task": task_description,
            "output": output,
            "timestamp": datetime.now().isoformat(),
            "session_id": session_id,
        }
        self.session_memory.append(entry)

        # Long-term memory (ChromaDB)
        metadata = {
            "agent": agent_name,
            "task": task_description[:200],
            "timestamp": entry["timestamp"],
            "session_id": session_id or "default",
        }

        # Store the full output text for semantic retrieval
        doc_id = self.vector_store.add(
            text=f"Agent: {agent_name}\nTask: {task_description}\n\n{output}",
            metadata=metadata,
        )

        log_info(f"[Memory] Stored output from '{agent_name}' ({len(output)} chars)")
        return doc_id

    def recall(self, query: str, top_k: int = 3) -> str:
        """
        Retrieve relevant past knowledge from long-term memory.
        Returns formatted text ready to inject into agent prompts.
        """
        results = self.vector_store.query(query_text=query, top_k=top_k)

        if not results:
            return ""

        parts = []
        for r in results:
            agent = r["metadata"].get("agent", "unknown")
            distance = r.get("distance", 0)
            relevance = f"{(1 - distance) * 100:.0f}%" if distance else "N/A"
            parts.append(
                f"**[{agent}]** (relevance: {relevance})\n{r['text'][:500]}"
            )

        return "### Relevant Past Knowledge\n\n" + "\n\n---\n\n".join(parts)

    def get_session_memory(self) -> list[dict]:
        """Get all outputs from the current session."""
        return self.session_memory

    def clear_session(self):
        """Clear current session memory (does not affect long-term storage)."""
        self.session_memory = []
        log_info("[Memory] Session memory cleared")

    def clear_all(self):
        """Clear both session and long-term memory."""
        self.session_memory = []
        self.vector_store.clear()
        log_info("[Memory] All memory cleared")

    def get_stats(self) -> dict:
        """Return memory statistics."""
        return {
            "session_entries": len(self.session_memory),
            "long_term_docs": self.vector_store.count(),
        }


# Singleton instance
_memory_manager: Optional[MemoryManager] = None


def get_memory_manager() -> MemoryManager:
    """Get or create the global MemoryManager instance."""
    global _memory_manager
    if _memory_manager is None:
        _memory_manager = MemoryManager()
    return _memory_manager
