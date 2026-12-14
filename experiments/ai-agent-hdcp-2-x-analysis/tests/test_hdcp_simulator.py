import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from hdcp_simulator import HDCP2XSimulator


def test_hdcp_handshake_flow():
    sim = HDCP2XSimulator()
    
    # Test initial state
    assert sim.session_state == "IDLE"
    
    # Test handshake initiation
    res_init = sim.initiate_handshake("MONITOR_303")
    assert res_init["status"] == "success"
    assert sim.session_state == "AKE_INIT"
    
    # Test receiver verification
    res_verify = sim.verify_receiver("VALID_SIG_XYZ")
    assert res_verify["status"] == "success"
    assert sim.session_state == "AKE_STORED_KM"


def test_agent_integration_and_routing():
    sim = HDCP2XSimulator()
    sim.initiate_handshake("MONITOR_404")
    sim.verify_receiver("SIG_ABC")
    
    analysis = sim.run_agent_analysis("Analyze HDCP 2.x handshake protocol sequence")
    
    # Verify vendor modules were executed and returned expected structure
    assert "routing" in analysis
    assert "flow_diagram" in analysis
    assert "trace_summary" in analysis
    assert "graph" in analysis["flow_diagram"].lower() or "flowchart" in analysis["flow_diagram"].lower()
    assert analysis["current_state"] == "AKE_STORED_KM"
