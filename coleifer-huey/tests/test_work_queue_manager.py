import sys
from pathlib import Path
import pytest

sys.path.insert(0, 'scripts')
from work_queue_manager import WorkQueue


def test_work_queue_priority_and_count(tmp_path):
    storage_path = str(tmp_path / "queue.json")
    queue = WorkQueue(storage_path=storage_path)

    assert queue.count() == 0
    assert queue.pop() is None
    assert queue.peek() is None

    queue.push(item_id="task_01", title="Analyze repo", priority=1)
    queue.push(item_id="task_02", title="Run tests", priority=5)

    assert queue.count() == 2
    assert queue.peek()["item_id"] == "task_02"

    next_item = queue.pop()
    assert next_item["item_id"] == "task_02"
    assert next_item["priority"] == 5
    assert queue.count() == 1

    last_item = queue.pop()
    assert last_item["item_id"] == "task_01"
    assert queue.count() == 0


def test_work_queue_fifo_order_for_same_priority(tmp_path):
    queue = WorkQueue(storage_path=str(tmp_path / "queue.json"))
    queue.push(item_id="first", title="First Task", priority=3)
    queue.push(item_id="second", title="Second Task", priority=3)
    queue.push(item_id="third", title="Third Task", priority=3)

    assert queue.pop()["item_id"] == "first"
    assert queue.pop()["item_id"] == "second"
    assert queue.pop()["item_id"] == "third"


def test_work_queue_persistence(tmp_path):
    storage_path = str(tmp_path / "persistent_queue.json")

    q1 = WorkQueue(storage_path=storage_path)
    q1.push(item_id="task_persist", title="Persist Me", priority=10, category="db")

    q2 = WorkQueue(storage_path=storage_path)
    assert q2.count() == 1
    item = q2.pop()
    assert item["item_id"] == "task_persist"
    assert item["category"] == "db"
    assert q2.count() == 0


def test_work_queue_in_memory_and_clear():
    queue = WorkQueue()
    queue.push(item_id="mem_01", title="In-memory task", priority=2)
    assert queue.count() == 1
    queue.clear()
    assert queue.count() == 0
