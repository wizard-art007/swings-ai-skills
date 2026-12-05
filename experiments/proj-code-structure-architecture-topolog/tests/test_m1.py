import sys
sys.path.insert(0, 'src')
from app.code_inspector import inspect_code_classes

def test_inspect_code_classes_basic():
    code = """
class OrderService:
    def create_order(self, item_id: str, quantity: int) -> bool:
        return True

class InventoryService:
    def reserve(self, item_id: str) -> bool:
        return True
"""
    result = inspect_code_classes(code)
    assert isinstance(result, dict)
    assert result["class_count"] == 2
    assert "OrderService" in result["classes"]
    assert "InventoryService" in result["classes"]
    assert "@startuml" in result["plantuml"]
    assert "class OrderService" in result["plantuml"]
    assert "class InventoryService" in result["plantuml"]
