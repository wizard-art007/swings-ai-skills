import sys
sys.path.insert(0, 'src')
from app.code_model import extract_code_model

def test_extract_code_model():
    sample_code = '''
class OrderService:
    def create_order(self, order_id: str):
        pass

class PaymentGateway:
    def process(self, amount: float):
        pass
'''
    result = extract_code_model(sample_code)
    assert isinstance(result, dict)
    assert 'plantuml' in result
    assert '@startuml' in result['plantuml']
    assert 'OrderService' in result['classes']
    assert 'PaymentGateway' in result['classes']
