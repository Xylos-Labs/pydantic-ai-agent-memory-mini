"""Pydantic AI toolset backed by agent-memory-mini.

Created by Umesh Tharuka Malaviarachchi at Xylos Labs.

Two tools give a Pydantic AI agent a local-first long-term memory:
notes are stored in a plain JSONL file through agent-memory-mini, so
they survive between runs and stay readable from the ``agent-memory``
CLI and its MCP server. No server and no API key.
"""

from __future__ import annotations

from pathlib import Path

from agent_memory import Memory
from pydantic_ai import FunctionToolset


class AgentMemoryToolset(FunctionToolset):
    """Remember and recall tools backed by agent-memory-mini.

    Args:
        store: Path to the JSONL store file. Defaults to the same
            resolution as the CLI, including ``AGENT_MEMORY_STORE``.
        session: Default session name for saved notes.
        semantic: Use TF-IDF semantic recall instead of keyword recall.
        graph: Also return memory-graph neighbours of recall matches.
    """

    def __init__(
        self,
        store: str | Path | None = None,
        *,
        session: str = "default",
        semantic: bool = False,
        graph: bool = False,
    ) -> None:
        super().__init__(id="agent-memory-mini")
        self.store = Path(store) if store else None
        self.session = session
        self.semantic = semantic
        self.graph = graph

        @self.tool_plain
        def agent_memory_remember(text: str, tags: list[str] | None = None) -> str:
            """Save an important fact, decision or observation to long-term memory.

            Use this when you learn something that should not be
            forgotten, so future runs can recall it.

            Args:
                text: The fact, decision or observation to save.
                tags: Optional short tags for grouping related notes,
                    for example ['ops'].
            """
            try:
                record = self._memory().remember(text, tags=tags or None)
            except ValueError as exc:
                return f"Could not save note: {exc}"
            return f"Saved note {record.get('id', '')}: {record.get('text', text)}"

        @self.tool_plain
        def agent_memory_recall(query: str, limit: int = 5) -> str:
            """Search long-term memory for notes saved in earlier runs.

            Use this before answering questions about past decisions,
            facts or observations.

            Args:
                query: What to look up in long-term memory, in plain words.
                limit: Maximum number of notes to return.
            """
            notes = self._memory().recall(
                query,
                limit=max(1, min(limit, 50)),
                semantic=self.semantic,
                graph=self.graph,
            )
            if not notes:
                return "No matching notes in memory."
            lines = []
            for note in notes:
                tags = ", ".join(note.get("tags", []))
                suffix = f" [tags: {tags}]" if tags else ""
                lines.append(f"- {note.get('text', '')}{suffix}")
            return "\n".join(lines)

    def _memory(self) -> Memory:
        return Memory(self.store, session=self.session)
