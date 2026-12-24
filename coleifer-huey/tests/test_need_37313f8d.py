from captools import load_tool

def test_work_queue_manager(tmp_path):
    m = load_tool('*', 'work_queue_manager')
    queue = m.WorkQueue(storage_path=str(tmp_path / "queue.json"))
    queue.push(item_id="task_01", title="Analyze repo", priority=1)
    queue.push(item_id="task_02", title="Run tests", priority=5)
    
    assert queue.count() == 2
    next_item = queue.pop()
    assert next_item["item_id"] == "task_02"
    assert queue.count() == 1
