from vendor.plantuml_stdlib_c4_plantuml.c4_generator import generate_c4_puml

def generate_c4_diagram(description: str) -> str:
    """
    Generates a C4-PlantUML diagram source from the extracted architecture description,
    handling edge cases and defensive validations per rules.
    """
    if not description or not isinstance(description, str):
        return "@startuml\nskinparam defaultTextAlignment center\nSystem(system, \"Empty System\", \"No description provided\")\n@enduml"
    
    try:
        puml = generate_c4_puml(description)
        if not puml or "@startuml" not in puml:
            return f"@startuml\n!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Container.puml\nSystem(system, \"Architecture\", \"{description}\")\n@enduml"
        return puml
    except Exception:
        return f"@startuml\n!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Container.puml\nSystem(system, \"Architecture\", \"{description}\")\n@enduml"
