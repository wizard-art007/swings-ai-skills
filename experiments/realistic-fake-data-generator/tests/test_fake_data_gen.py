import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from fake_data_gen import RealisticDataGenerator, MockUser, MockProduct


def test_generator_users_structure():
    gen = RealisticDataGenerator(seed=42)
    users = gen.generate_users(count=3, locale="en")
    
    assert len(users) == 3
    for u in users:
        assert "first_name" in u
        assert "last_name" in u
        assert "email" in u
        assert "city" in u
        assert isinstance(u["age"], int)
        assert isinstance(u["active"], bool)


def test_generator_localization():
    gen = RealisticDataGenerator(seed=123)
    es_users = gen.generate_users(count=2, locale="es")
    fr_users = gen.generate_users(count=2, locale="fr")
    
    assert len(es_users) == 2
    assert len(fr_users) == 2


def test_generator_catalog():
    gen = RealisticDataGenerator(seed=77)
    catalog = gen.generate_catalog(count=4, category="Electronics")
    
    assert len(catalog) == 4
    for item in catalog:
        assert item["category"] == "Electronics"
        assert item["sku"].startswith("SKU-")
        assert isinstance(item["price"], float)
        assert isinstance(item["in_stock"], bool)


def test_vendor_plantuml_integration():
    gen = RealisticDataGenerator()
    uml = gen.generate_schema_plantuml()
    
    assert isinstance(uml, str)
    assert len(uml) > 0
    # The parser should identify our classes
    assert "MockUser" in uml or "class" in uml
