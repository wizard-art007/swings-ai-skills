import sys
sys.path.insert(0, 'src')

from app.blueprint_composer import compose_blueprint
from app.code_inspector import inspect_code_classes
from app.topology_builder import build_topology_diagram


def test_compose_blueprint_empty_inputs():
    res = compose_blueprint(service_code="", topology_text="", service_name="")
    assert res["service_name"] == "Service"
    assert res["class_inventory"] == {}
    assert "@startuml" in res["class_diagram"]
    assert "# Architecture Blueprint: Service" in res["markdown_report"]


def test_compose_blueprint_with_mermaid_engine():
    code = "class OrderManager:\n    def process(self): pass"
    topology = "OrderManager -> Database"
    res = compose_blueprint(
        service_code=code,
        topology_text=topology,
        service_name="OrderSystem",
        engine="mermaid"
    )
    assert res["service_name"] == "OrderSystem"
    assert "OrderManager" in res["class_inventory"]
    assert "# Architecture Blueprint: OrderSystem" in res["markdown_report"]
    assert "## Component Topology" in res["markdown_report"]
    assert "## Class Structure" in res["markdown_report"]


def test_topology_builder_dict_keys():
    topology = "A -> B\nB -> C"
    res = build_topology_diagram(topology, engine="plantuml")
    assert res["engine"] == "plantuml"
    assert res["connections_count"] == 2
    assert res["connection_count"] == 2
    assert "diagram_source" in res
    assert "topology_diagram" in res
    assert "plantuml" in res
