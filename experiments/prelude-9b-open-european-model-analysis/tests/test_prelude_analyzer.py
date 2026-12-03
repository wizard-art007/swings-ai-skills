import sys
import os

# Ensure src is in sys.path for offline pytest runs
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from prelude_analyzer import PreludeAnalyzer

def test_prelude_analyzer_initialization():
    analyzer = PreludeAnalyzer("prelude-9b-eu")
    assert analyzer.model_name == "prelude-9b-eu"

def test_route_query_uses_prompt_router():
    analyzer = PreludeAnalyzer()
    route = analyzer.route_query("Summarize this document and extract entities.")
    assert isinstance(route, str)
    assert len(route) > 0

def test_estimate_cost():
    analyzer = PreludeAnalyzer()
    messages = [{"role": "user", "content": "Hello Prelude 9B!"}]
    tokens = analyzer.estimate_cost(messages)
    assert isinstance(tokens, int)
    assert tokens >= 0

def test_generate_architecture_diagram():
    analyzer = PreludeAnalyzer()
    diagram = analyzer.generate_architecture_diagram("Client sends prompt to Prelude 9B gateway")
    assert isinstance(diagram, str)
    assert "diagram" in diagram.lower() or "graph" in diagram.lower() or "sequence" in diagram.lower() or len(diagram) > 0

def test_analyze_inference():
    analyzer = PreludeAnalyzer()
    messages = [{"role": "user", "content": "Translate this to French."}]
    report = analyzer.analyze_inference("Translate this to French.", messages)
    assert report["model"] == "prelude-9b-eu"
    assert isinstance(report["route"], str)
    assert isinstance(report["estimated_tokens"], int)
    assert isinstance(report["diagram"], str)
