import sys
import os

# Add src to sys.path for offline testing
SRC_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '../src'))
if SRC_PATH not in sys.path:
    sys.path.insert(0, SRC_PATH)

from affresco_simulator import AffrescoAppSimulator


def test_simulator_initialization():
    simulator = AffrescoAppSimulator("TestApp")
    assert simulator.app_name == "TestApp"
    assert "header" in simulator.components
    assert "main_view" in simulator.components
    assert "footer" in simulator.components


def test_process_prompt_reprogramming():
    simulator = AffrescoAppSimulator("TestApp")
    
    # Test header prompt routing & reprogramming
    result = simulator.process_prompt("Update the navigation header style")
    assert result["target"] == "header"
    assert simulator.components["header"]["theme"] == "ai-reprogrammed-dark"
    assert len(simulator.reprogram_history) == 1

    # Test footer prompt routing & reprogramming
    result2 = simulator.process_prompt("Optimize the status bar footer")
    assert result2["target"] == "footer"
    assert simulator.components["footer"]["status"] == "ai-optimized"
    assert len(simulator.reprogram_history) == 2


def test_export_topology_mermaid():
    simulator = AffrescoAppSimulator("TestApp")
    simulator.process_prompt("Enhance dashboard layout")
    
    mermaid_code = simulator.export_topology_mermaid()
    assert isinstance(mermaid_code, str)
    assert len(mermaid_code) > 0
    # Ensure vendor diagram helper formatted successfully
    assert "graph" in mermaid_code.lower() or "subgraph" in mermaid_code.lower() or "header" in mermaid_code.lower()
