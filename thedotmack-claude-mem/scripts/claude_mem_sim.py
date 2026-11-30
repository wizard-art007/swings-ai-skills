"""
Claude-Mem Simulator: Offline memory engine capturing agent session observations,
compressing them into long-term memories via LLM summaries, and injecting relevant
context into future sessions.
"""

from dataclasses import dataclass
import json
import re
from typing import Callable, Dict, List, Optional, Tuple


@dataclass
class Observation:
    session_id: str
    action_type: str
    details: str
    timestamp: float = 0.0


@dataclass
class MemoryEntry:
    memory_id: str
    session_id: str
    summary: str
    tags: List[str]
    key_takeaways: List[str]


class ClaudeMem:
    """
    Persistent Context Engine that records session events, compresses session history
    using LLM-driven summarization, and injects relevant context into new sessions.
    """

    def __init__(self) -> None:
        self.observations: Dict[str, List[Observation]] = {}
        self.memories: List[MemoryEntry] = []
        self._next_mem_id = 1

    def record_observation(
        self, session_id: str, action_type: str, details: str, timestamp: float = 0.0
    ) -> Observation:
        """Record a single action or observation during an active session."""
        obs = Observation(
            session_id=session_id,
            action_type=action_type,
            details=details,
            timestamp=timestamp,
        )
        if session_id not in self.observations:
            self.observations[session_id] = []
        self.observations[session_id].append(obs)
        return obs

    def compress_session(
        self,
        session_id: str,
        llm_fn: Optional[Callable[[str], str]] = None,
    ) -> MemoryEntry:
        """
        Compress recorded observations for a session into a MemoryEntry.
        Uses llm_fn if provided; otherwise falls back to deterministic rule summarizer.
        """
        obs_list = self.observations.get(session_id, [])
        if not obs_list:
            raise ValueError(f"No observations found for session '{session_id}'")

        obs_text = "\n".join(
            f"[{o.action_type}] {o.details}" for o in obs_list
        )

        summary = ""
        tags: List[str] = []
        takeaways: List[str] = []

        if llm_fn is not None:
            prompt = (
                f"Compress session '{session_id}' observations into a structured memory:\n"
                f"{obs_text}\n\n"
                "Provide:\nSummary: ...\nTags: tag1, tag2\nTakeaways:\n- ...\n- ..."
            )
            llm_response = llm_fn(prompt)
            summary, tags, takeaways = self._parse_llm_response(llm_response)

        if not summary:
            summary = (
                f"Session {session_id} included {len(obs_list)} actions covering "
                + ", ".join(sorted(set(o.action_type for o in obs_list)))
            )
            words = set(re.findall(r"\w{4,}", obs_text.lower()))
            tags = list(words)[:5]
            takeaways = [
                o.details for o in obs_list if o.action_type in ("decision", "error")
            ]
            if not takeaways:
                takeaways = [o.details for o in obs_list[:2]]

        mem_id = f"mem_{self._next_mem_id}"
        self._next_mem_id += 1
        entry = MemoryEntry(
            memory_id=mem_id,
            session_id=session_id,
            summary=summary,
            tags=[t.strip().lower() for t in tags if t.strip()],
            key_takeaways=takeaways,
        )
        self.memories.append(entry)
        return entry

    def _parse_llm_response(self, text: str) -> Tuple[str, List[str], List[str]]:
        summary = ""
        tags: List[str] = []
        takeaways: List[str] = []

        lines = text.strip().splitlines()
        in_takeaways = False
        for line in lines:
            line_str = line.strip()
            if line_str.lower().startswith("summary:"):
                summary = line_str[len("summary:"):].strip()
                in_takeaways = False
            elif line_str.lower().startswith("tags:"):
                tags_part = line_str[len("tags:"):].strip()
                tags = [t.strip() for t in tags_part.split(",") if t.strip()]
                in_takeaways = False
            elif line_str.lower().startswith("takeaways:"):
                in_takeaways = True
            elif in_takeaways and (line_str.startswith("-") or line_str.startswith("*")):
                takeaways.append(line_str.lstrip("-* ").strip())
            elif in_takeaways and line_str:
                takeaways.append(line_str)

        return summary, tags, takeaways

    def search_memory(self, query: str, top_k: int = 3) -> List[Tuple[MemoryEntry, float]]:
        """
        Search memories matching query based on term relevance score.
        Returns list of (MemoryEntry, score) tuples ordered by score descending.
        """
        query_terms = set(re.findall(r"\w+", query.lower()))
        if not query_terms:
            return []

        results: List[Tuple[MemoryEntry, float]] = []
        for mem in self.memories:
            score = 0.0
            content = f"{mem.summary} {' '.join(mem.tags)} {' '.join(mem.key_takeaways)}".lower()
            for term in query_terms:
                if term in mem.tags:
                    score += 3.0
                if term in content:
                    score += 1.0

            if score > 0:
                results.append((mem, score))

        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]

    def inject_context(self, user_query: str, top_k: int = 2) -> str:
        """
        Build an injected persistent context header for a new session prompt based on retrieved memories.
        """
        matches = self.search_memory(user_query, top_k=top_k)
        if not matches:
            return f"User Prompt: {user_query}"

        context_lines = ["[PERSISTENT MEMORY CONTEXT]"]
        for mem, _score in matches:
            context_lines.append(f"Memory ({mem.session_id}): {mem.summary}")
            if mem.key_takeaways:
                context_lines.append(" Key takeaways:")
                for kw in mem.key_takeaways:
                    context_lines.append(f"  - {kw}")
        context_lines.append(f"[END MEMORY CONTEXT]\nUser Prompt: {user_query}")
        return "\n".join(context_lines)

    def to_json(self) -> str:
        """Export system memory state to JSON format."""
        data = {
            "observations": {
                sid: [
                    {
                        "session_id": o.session_id,
                        "action_type": o.action_type,
                        "details": o.details,
                        "timestamp": o.timestamp,
                    }
                    for o in obs
                ]
                for sid, obs in self.observations.items()
            },
            "memories": [
                {
                    "memory_id": m.memory_id,
                    "session_id": m.session_id,
                    "summary": m.summary,
                    "tags": m.tags,
                    "key_takeaways": m.key_takeaways,
                }
                for m in self.memories
            ],
            "next_mem_id": self._next_mem_id,
        }
        return json.dumps(data, indent=2)

    def from_json(self, json_str: str) -> None:
        """Import system memory state from JSON format."""
        data = json.loads(json_str)
        self.observations = {
            sid: [Observation(**o) for o in obs]
            for sid, obs in data.get("observations", {}).items()
        }
        self.memories = [MemoryEntry(**m) for m in data.get("memories", [])]
        self._next_mem_id = data.get("next_mem_id", len(self.memories) + 1)
