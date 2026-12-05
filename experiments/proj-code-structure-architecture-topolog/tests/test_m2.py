import sys
sys.path.insert(0, 'src')
from app.topology_builder import build_topology_diagram

def test_build_topology_diagram_plantuml_and_mermaid():
    topology = "ApiGateway -> OrderService\nOrderService -> InventoryService"
    
    puml_res = build_topology_diagram(topology, engine="plantuml", kind="component")
    assert puml_res["engine"] == "plantuml"
    assert puml_res["connections_count"] == 2
    assert "OrderService" in puml_res["diagram_source"]
    
    merm_res = build_topology_diagram(topology, engine="mermaid", kind="flowchart")
    assert merm_res["engine"] == "mermaid"
    assert "OrderService" in merm_res["diagram_source"]
