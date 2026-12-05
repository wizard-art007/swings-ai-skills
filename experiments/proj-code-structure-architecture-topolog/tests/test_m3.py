import sys
sys.path.insert(0, 'src')
from app.blueprint_composer import compose_blueprint

def test_compose_blueprint():
    code = """
class PaymentGateway:
    def charge(self, amount: float) -> bool:
        return True
"""
    topology = "CheckoutService -> PaymentGateway"
    
    blueprint = compose_blueprint(
        service_code=code,
        topology_text=topology,
        service_name="PaymentService"
    )
    
    assert blueprint["service_name"] == "PaymentService"
    assert "PaymentGateway" in blueprint["class_inventory"]
    assert "@startuml" in blueprint["class_diagram"]
    assert "PaymentGateway" in blueprint["topology_diagram"]
    
    report = blueprint["markdown_report"]
    assert "# Architecture Blueprint: PaymentService" in report
    assert "## Component Topology" in report
    assert "## Class Structure" in report
    assert "PaymentGateway" in report
