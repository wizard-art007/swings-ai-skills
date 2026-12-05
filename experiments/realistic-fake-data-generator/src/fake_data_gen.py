"""
Realistic Fake Data Generator
A small offline Python utility (<300 lines) to generate realistic localized mock data
for UI testing and mockups instead of placeholder text.
Integrates vendor.plantuml_plantuml to automatically generate structural class/data-model
diagrams of the generated data schemas for UI mock validation.
"""

import random
import sys
from typing import Dict, List, Any, Optional
from vendor.plantuml_plantuml.class_diagram_generator import parse_source


FIRST_NAMES = {
    "en": ["Alice", "Bob", "Charlie", "Diana", "Ethan", "Fiona", "George", "Hannah"],
    "es": ["Alejandro", "Beatriz", "Carlos", "Diana", "Emilio", "Fernanda", "Gabriel", "Helena"],
    "fr": ["Antoine", "Béatrice", "Cédric", "Delphine", "Éric", "Flavie", "Guillaume", "Hélène"]
}

LAST_NAMES = {
    "en": ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis"],
    "es": ["García", "Rodríguez", "Martínez", "López", "González", "Pérez", "Sánchez", "Ramírez"],
    "fr": ["Martin", "Bernard", "Thomas", "Petit", "Robert", "Richard", "Durand", "Dubois"]
}

CITIES = {
    "en": ["New York", "Austin", "Seattle", "Chicago", "Boston", "Denver"],
    "es": ["Madrid", "Barcelona", "Valencia", "Sevilla", "Bilbao", "Málaga"],
    "fr": ["Paris", "Lyon", "Marseille", "Bordeaux", "Lille", "Nantes"]
}

EMAIL_DOMAINS = ["example.com", "mockui.test", "sample.org", "demo.net"]


class MockUser:
    """Represents a mock user profile for UI testing."""
    def __init__(self, locale: str = "en", role: str = "Standard"):
        self.locale = locale
        self.role = role
        self.first_name = random.choice(FIRST_NAMES.get(locale, FIRST_NAMES["en"]))
        self.last_name = random.choice(LAST_NAMES.get(locale, LAST_NAMES["en"]))
        self.email = f"{self.first_name.lower()}.{self.last_name.lower()}@{random.choice(EMAIL_DOMAINS)}"
        self.city = random.choice(CITIES.get(locale, CITIES["en"]))
        self.age = random.randint(18, 70)
        self.active = random.choice([True, False])

    def to_dict(self) -> Dict[str, Any]:
        return {
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "city": self.city,
            "age": self.age,
            "active": self.active,
            "role": self.role
        }


class MockProduct:
    """Represents a mock e-commerce product for UI catalogs."""
    def __init__(self, category: str = "General"):
        self.category = category
        self.sku = f"SKU-{random.randint(10000, 99999)}"
        self.price = round(random.uniform(5.0, 499.99), 2)
        self.in_stock = random.choice([True, True, False])

    def to_dict(self) -> Dict[str, Any]:
        return {
            "sku": self.sku,
            "category": self.category,
            "price": self.price,
            "in_stock": self.in_stock
        }


class RealisticDataGenerator:
    """Main facade for generating localized mock datasets and schema diagrams."""
    
    def __init__(self, seed: Optional[int] = None):
        if seed is not None:
            random.seed(seed)

    def generate_users(self, count: int = 5, locale: str = "en") -> List[Dict[str, Any]]:
        users = [MockUser(locale=locale) for _ in range(count)]
        return [u.to_dict() for u in users]

    def generate_catalog(self, count: int = 5, category: str = "General") -> List[Dict[str, Any]]:
        products = [MockProduct(category=category) for _ in range(count)]
        return [p.to_dict() for p in products]

    def generate_schema_plantuml(self) -> str:
        """
        Uses vendor.plantuml_plantuml (parse_source) to inspect our own classes
        and generate a PlantUML class diagram representing the mock data model.
        """
        import inspect
        source_code = inspect.getsource(MockUser) + "\n" + inspect.getsource(MockProduct)
        plantuml_output = parse_source(source_code, include_private=False)
        return plantuml_output
