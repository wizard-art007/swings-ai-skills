from captools import load_tool

def test_plantuml_class_generation():
    mod = load_tool('plantuml-plantuml', 'class_diagram_generator')
    source = "class Sample:\n    def __init__(self):\n        pass\n"
    res = mod.parse_source(source, include_private=True)
    assert isinstance(res, str)
    assert "class Sample" in res
