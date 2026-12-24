import json
from pathlib import Path
from typing import Any, Dict, List, Optional


class WorkQueue:
    """Lightweight JSON/in-memory prioritized task queue manager."""

    def __init__(self, storage_path: Optional[str] = None):
        self.storage_path = Path(storage_path) if storage_path else None
        self._items: List[Dict[str, Any]] = []
        self._counter = 0
        if self.storage_path and self.storage_path.exists():
            self._load()

    def _load(self) -> None:
        if not self.storage_path or not self.storage_path.exists():
            return
        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    self._items = data
                elif isinstance(data, dict) and "items" in data:
                    self._items = data.get("items", [])
                max_ord = 0
                for item in self._items:
                    if "_order" in item and isinstance(item["_order"], int):
                        max_ord = max(max_ord, item["_order"])
                self._counter = max_ord
        except Exception:
            self._items = []

    def _save(self) -> None:
        if not self.storage_path:
            return
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump({"items": self._items}, f, indent=2)

    def push(self, item_id: str, title: str, priority: int = 1, **kwargs) -> Dict[str, Any]:
        """Push an item to the queue. Higher priority items are popped first."""
        self._counter += 1
        item = {
            "item_id": item_id,
            "title": title,
            "priority": priority,
            "_order": self._counter,
        }
        item.update(kwargs)
        self._items.append(item)
        self._save()

        res = dict(item)
        res.pop("_order", None)
        return res

    def count(self) -> int:
        """Return the current number of items in the queue."""
        return len(self._items)

    def pop(self) -> Optional[Dict[str, Any]]:
        """Remove and return the highest priority item (FIFO for tied priorities)."""
        if not self._items:
            return None

        best_idx = 0
        best_item = self._items[0]
        for idx in range(1, len(self._items)):
            item = self._items[idx]
            p_best = best_item.get("priority", 1)
            p_item = item.get("priority", 1)
            if p_item > p_best:
                best_idx = idx
                best_item = item
            elif p_item == p_best:
                o_best = best_item.get("_order", 0)
                o_item = item.get("_order", 0)
                if o_item < o_best:
                    best_idx = idx
                    best_item = item

        popped = self._items.pop(best_idx)
        self._save()

        res = dict(popped)
        res.pop("_order", None)
        return res

    def peek(self) -> Optional[Dict[str, Any]]:
        """Return the highest priority item without removing it."""
        if not self._items:
            return None
        best_item = max(
            self._items,
            key=lambda x: (x.get("priority", 1), -x.get("_order", 0))
        )
        res = dict(best_item)
        res.pop("_order", None)
        return res

    def clear(self) -> None:
        """Clear all items from the queue."""
        self._items = []
        self._save()
