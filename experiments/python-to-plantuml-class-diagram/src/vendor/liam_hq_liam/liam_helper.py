"""
Liam ERD Helper Script
Converts text descriptions of database schemas into Mermaid or PlantUML ER diagrams
and handles rendering via Kroki.
"""

from typing import Any, Dict, List, Tuple
import requests


def parse_description_to_erd(description: str) -> Dict[str, Any]:
    """
    Parses a text description into structured entity and relationship data.
    """
    entities: Dict[str, List[Tuple[str, str, str]]] = {}
    relationships: List[Tuple[str, str, str, str]] = []

    lines = [line.strip() for line in description.strip().split("\n") if line.strip()]

    for line in lines:
        # Check for explicit relationships
        if "->" in line:
            parts = line.split("->")
            e1 = parts[0].strip().replace(" ", "_").upper()
            e2 = parts[1].strip().replace(" ", "_").upper()
            relationships.append((e1, "||--o{", e2, "has"))
            continue

        if " has many " in line.lower():
            parts = line.lower().split(" has many ")
            e1 = parts[0].strip().replace(" ", "_").upper()
            e2 = parts[1].strip().replace(" ", "_").upper()
            relationships.append((e1, "||--o{", e2, "has"))
            continue

        if " belongs to " in line.lower():
            parts = line.lower().split(" belongs to ")
            e1 = parts[0].strip().replace(" ", "_").upper()
            e2 = parts[1].strip().replace(" ", "_").upper()
            relationships.append((e1, "}o--||", e2, "belongs to"))
            continue

        # Check for table definition with parenthesized columns: TableName (id int, name string)
        if "(" in line and ")" in line:
            table_part, cols_part = line.split("(", 1)
            table_name = table_part.strip().replace(" ", "_").upper()
            cols_str = cols_part.rstrip(")").strip()
            cols = []
            if cols_str:
                for col in cols_str.split(","):
                    col = col.strip()
                    if not col:
                        continue
                    col_parts = col.split()
                    if len(col_parts) >= 2:
                        cname = col_parts[0]
                        ctype = col_parts[1]
                    else:
                        cname = col_parts[0]
                        ctype = "string"

                    key = ""
                    if cname.lower() == "id":
                        key = "PK"
                    elif cname.lower().endswith("_id"):
                        key = "FK"

                    cols.append((ctype, cname, key))
            entities[table_name] = cols

        # Check for colon entity formatting: TableName: id int, name string
        elif ":" in line:
            table_name, cols_part = line.split(":", 1)
            table_name = table_name.strip().replace(" ", "_").upper()
            cols = []
            for col in cols_part.split(","):
                col = col.strip()
                if not col:
                    continue
                col_parts = col.split()
                if len(col_parts) >= 2:
                    cname = col_parts[0]
                    ctype = col_parts[1]
                else:
                    cname = col_parts[0]
                    ctype = "string"

                key = ""
                if cname.lower() == "id":
                    key = "PK"
                elif cname.lower().endswith("_id"):
                    key = "FK"

                cols.append((ctype, cname, key))
            entities[table_name] = cols

        else:
            clean_name = line.replace(" ", "_").upper()
            if clean_name not in entities:
                entities[clean_name] = [("int", "id", "PK")]

    return {"entities": entities, "relationships": relationships}


def generate_mermaid_erd(erd_data: Dict[str, Any]) -> str:
    """
    Generates Mermaid erDiagram markup from structured ERD data.
    """
    lines = ["erDiagram"]

    for e1, rel, e2, label in erd_data.get("relationships", []):
        lines.append(f'    {e1} {rel} {e2} : "{label}"')

    for entity, cols in erd_data.get("entities", {}).items():
        if cols:
            lines.append(f"    {entity} {{")
            for ctype, cname, ckey in cols:
                key_str = f" {ckey}" if ckey else ""
                lines.append(f"        {ctype} {cname}{key_str}")
            lines.append("    }")
        else:
            lines.append(f"    {entity}")

    return "\n".join(lines)


def generate_plantuml_erd(erd_data: Dict[str, Any]) -> str:
    """
    Generates PlantUML ERD markup from structured ERD data.
    """
    lines = ["@startuml", "hide circle", "skinparam roundcorner 5"]

    for entity, cols in erd_data.get("entities", {}).items():
        lines.append(f"entity {entity} {{")
        for ctype, cname, ckey in cols:
            prefix = "*" if ckey == "PK" else ("+" if ckey == "FK" else " ")
            lines.append(f"  {prefix} {cname} : {ctype}")
        lines.append("}")

    for e1, rel, e2, label in erd_data.get("relationships", []):
        lines.append(f"{e1} -- {e2} : {label}")

    lines.append("@enduml")
    return "\n".join(lines)


def generate_diagram_source(description: str, diagram_type: str = "mermaid") -> str:
    """
    Turns a short text description into diagram source (Mermaid or PlantUML).
    """
    erd_data = parse_description_to_erd(description)
    if diagram_type.lower() == "plantuml":
        return generate_plantuml_erd(erd_data)
    return generate_mermaid_erd(erd_data)


def render_diagram_kroki(
    source: str,
    diagram_type: str = "mermaid",
    output_format: str = "svg",
    kroki_base_url: str = "https://kroki.io",
) -> bytes:
    """
    Renders diagram via Kroki POST endpoint.
    """
    url = f"{kroki_base_url.rstrip('/')}/{diagram_type.lower()}/{output_format.lower()}"
    response = requests.post(url, json={"diagram_source": source}, timeout=10)
    response.raise_for_status()
    return response.content
