import sys
sys.path.insert(0, 'src')
from app.blueprint import build_alignment_blueprint

def test_build_alignment_blueprint():
    arch_spec = 'OrderService -> PaymentGateway\nOrderService -> NotificationWorker'
    source_code = '''
class OrderService:
    def submit(self):
        pass

class PaymentGateway:
    def charge(self):
        pass
'''
    result = build_alignment_blueprint(arch_spec, source_code, engine='mermaid')
    assert isinstance(result, dict)
    assert 'aligned_components' in result
    assert 'missing_components' in result
    assert 'coverage_pct' in result
    assert 'OrderService' in result['aligned_components']
    assert 'PaymentGateway' in result['aligned_components']
    assert 'NotificationWorker' in result['missing_components']
    assert 60.0 <= result['coverage_pct'] <= 70.0
    assert '# Architecture & Code Alignment Blueprint' in result['report_markdown']
