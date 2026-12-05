# Realistic Fake Data Generator

## Idea
A small offline Python utility (<300 lines) to generate realistic localized mock data (names, emails, cities, products, SKUs) for UI testing and mockups instead of repetitive placeholder text like "John Doe".

## How It Works
- Provides `MockUser` and `MockProduct` classes with localization support (`en`, `es`, `fr`).
- Exposes `RealisticDataGenerator` to quickly bulk-produce test dictionaries.
- Integrates the vendor skill `plantuml-plantuml` (`parse_source`) to inspect the utility's data classes and automatically generate a structural PlantUML class diagram of the mock schema for UI design documentation.

## Skill Tool Used
- `vendor.plantuml_plantuml.class_diagram_generator.parse_source`: Used to inspect Python source code of mock entities and construct UML class diagrams representing the data structures.

## How to Run
```bash
python3 -m unittest discover tests
```

## What Was Learned
Generating realistic localized data vastly improves UI mock fidelity and catches layout bugs early. Combining mock data generation with automated UML class parsing (`plantuml-plantuml`) bridges backend data design and frontend component layout documentation seamlessly within strict offline limits.
