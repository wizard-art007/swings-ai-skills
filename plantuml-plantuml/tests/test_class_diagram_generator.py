import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from class_diagram_generator import parse_source, ClassDiagramGenerator


def test_parse_source_returns_string():
    source = "class Sample:\n    def __init__(self):\n        pass\n"
    res = parse_source(source, include_private=True)
    assert isinstance(res, str)


def test_parse_source_contains_class_name():
    source = "class Sample:\n    def __init__(self):\n        pass\n"
    res = parse_source(source, include_private=True)
    assert "class Sample" in res


def test_parse_source_default_include_private():
    source = "class Foo:\n    pass\n"
    res = parse_source(source)
    assert "class Foo" in res


def test_parse_source_multiple_classes():
    source = "class A:\n    pass\n\nclass B:\n    pass\n"
    res = parse_source(source)
    assert "class A" in res
    assert "class B" in res


def test_parse_source_invalid_syntax():
    res = parse_source("def broken(:\n")
    assert isinstance(res, str)
    assert "@startuml" in res


def test_generator_include_private_flag():
    gen = ClassDiagramGenerator(include_private=False)
    res = gen.generate("class X:\n    pass\n")
    assert "class X" in res
