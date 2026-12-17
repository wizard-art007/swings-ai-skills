"""
ERD Generator module for producing ER diagrams from schema descriptions or text formats.
"""

import json
import re
from typing import Dict, List, Optional, Tuple, Set, Any


def _normalize_entity_name(name: str) -> str:
    """Clean up and capitalize entity name, applying singularization where appropriate."""
    name = name.strip()
    name = re.sub(r'[\'\"`\[\];(),]', '', name)
    if not name:
        return ""
    name = name[0].upper() + name[1:]
    
    # Singularize common plural endings
    if name.endswith('ies') and len(name) > 4:
        name = name[:-3] + 'y'
    elif name.endswith('s') and not name.endswith(('ss', 'us', 'is', 'as', 'os')) and len(name) > 3:
        name = name[:-1]
    return name


def parse_description(text: str) -> Tuple[List[str], List[Dict[str, str]], Dict[str, List[str]]]:
    """
    Parse text descriptions, SQL DDL, or schema definitions into entities, relationships, and attributes.

    Returns:
        entities: List of normalized entity names sorted alphabetically.
        relationships: List of relationship dicts ('from', 'to', 'type', 'label').
        attributes: Dict mapping entity name to list of attribute strings.
    """
    entities: Set[str] = set()
    relationships: List[Dict[str, str]] = []
    attributes: Dict[str, List[str]] = {}

    if not text or not text.strip():
        return [], [], {}

    # 1. SQL CREATE TABLE parser
    sql_tables = re.findall(
        r'CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?([a-zA-Z0-9_"]+)\s*\((.*?)\);',
        text,
        re.IGNORECASE | re.DOTALL
    )
    if sql_tables:
        for table_name, body in sql_tables:
            clean_table = _normalize_entity_name(table_name)
            entities.add(clean_table)
            attributes[clean_table] = []

            col_lines = [line.strip() for line in body.split(',') if line.strip()]
            for col in col_lines:
                if col.upper().startswith(('PRIMARY KEY', 'FOREIGN KEY', 'CONSTRAINT', 'KEY', 'UNIQUE', 'INDEX')):
                    fk_match = re.search(r'FOREIGN\s+KEY\s*\((.*?)\)\s*REFERENCES\s+([a-zA-Z0-9_"]+)', col, re.IGNORECASE)
                    if fk_match:
                        ref_table = _normalize_entity_name(fk_match.group(2))
                        entities.add(ref_table)
                        relationships.append({
                            'from': ref_table,
                            'to': clean_table,
                            'type': '1:N',
                            'label': 'has'
                        })
                    continue
                parts = col.split()
                if len(parts) >= 2:
                    col_name = parts[0].strip('`"[]')
                    col_type = parts[1].strip('`"[]')
                    attributes[clean_table].append(f"{col_type} {col_name}")
        return sorted(list(entities)), relationships, attributes

    # 2. Natural language pattern matching
    # Pattern: X has many Y
    has_many_matches = re.findall(r'([A-Za-z0-9_]+)\s+has\s+many\s+([A-Za-z0-9_]+)', text, re.IGNORECASE)
    for src, dst in has_many_matches:
        src_e = _normalize_entity_name(src)
        dst_e = _normalize_entity_name(dst)
        entities.add(src_e)
        entities.add(dst_e)
        relationships.append({
            'from': src_e,
            'to': dst_e,
            'type': '1:N',
            'label': 'has many'
        })

    # Pattern: X has one Y
    has_one_matches = re.findall(r'([A-Za-z0-9_]+)\s+has\s+one\s+([A-Za-z0-9_]+)', text, re.IGNORECASE)
    for src, dst in has_one_matches:
        src_e = _normalize_entity_name(src)
        dst_e = _normalize_entity_name(dst)
        entities.add(src_e)
        entities.add(dst_e)
        relationships.append({
            'from': src_e,
            'to': dst_e,
            'type': '1:1',
            'label': 'has one'
        })

    # Pattern: X belongs to Y
    belongs_matches = re.findall(r'([A-Za-z0-9_]+)\s+belongs\s+to\s+([A-Za-z0-9_]+)', text, re.IGNORECASE)
    for src, dst in belongs_matches:
        src_e = _normalize_entity_name(src)
        dst_e = _normalize_entity_name(dst)
        entities.add(src_e)
        entities.add(dst_e)
        relationships.append({
            'from': dst_e,
            'to': src_e,
            'type': '1:N',
            'label': 'belongs to'
        })

    # Pattern: X many to many Y
    m2m_matches = re.findall(r'([A-Za-z0-9_]+)\s+many\s+to\s+many\s+([A-Za-z0-9_]+)', text, re.IGNORECASE)
    for src, dst in m2m_matches:
        src_e = _normalize_entity_name(src)
        dst_e = _normalize_entity_name(dst)
        entities.add(src_e)
        entities.add(dst_e)
        relationships.append({
            'from': src_e,
            'to': dst_e,
            'type': 'N:M',
            'label': 'many to many'
        })

    # 3. Entity definition schema pattern: Entity(id, field1, field2)
    entity_defs = re.findall(r'([A-Za-z0-9_]+)\s*\(([^)]+)\)', text)
    if entity_defs and not relationships:
        for ent_name, fields_str in entity_defs:
            clean_ent = _normalize_entity_name(ent_name)
            entities.add(clean_ent)
            attributes[clean_ent] = []
            fields = [f.strip() for f in fields_str.split(',') if f.strip()]
            for f in fields:
                attributes[clean_ent].append(f)
                if f.endswith('_id'):
                    ref_ent = _normalize_entity_name(f[:-3])
                    entities.add(ref_ent)
                    relationships.append({
                        'from': ref_ent,
                        'to': clean_ent,
                        'type': '1:N',
                        'label': 'has'
                    })

    # Fallback entity extraction if no structured relationships or schema patterns matched
    if not entities:
        words = re.findall(r'\b[A-Za-z0-9_]+\b', text)
        skip = {'has', 'many', 'one', 'to', 'belongs', 'a', 'an', 'the', 'in', 'of', 'and', 'or', 'is', 'are', 'with'}
        found = [w for w in words if w.lower() not in skip]
        for w in found:
            entities.add(_normalize_entity_name(w))

    return sorted(list(entities)), relationships, attributes


def _format_mermaid(entities: List[str], relationships: List[Dict[str, str]], attributes: Dict[str, List[str]]) -> str:
    """Generate Mermaid syntax erDiagram string."""
    lines = ["erDiagram"]

    for ent in entities:
        if ent in attributes and attributes[ent]:
            lines.append(f"    {ent} {{")
            for attr in attributes[ent]:
                lines.append(f"        {attr}")
            lines.append("    }")
        elif not relationships:
            lines.append(f"    {ent}")

    for rel in relationships:
        rel_type = rel.get('type', '1:N')
        symbol = "||--o{"
        if rel_type == '1:1':
            symbol = "||--||"
        elif rel_type == 'N:M':
            symbol = "}o--o{"
        elif rel_type == 'N:1':
            symbol = "}o--||"

        label = rel.get('label', '')
        if label:
            lines.append(f"    {rel['from']} {symbol} {rel['to']} : \"{label}\"")
        else:
            lines.append(f"    {rel['from']} {symbol} {rel['to']}")

    return "\n".join(lines)


def _format_dbml(entities: List[str], relationships: List[Dict[str, str]], attributes: Dict[str, List[str]]) -> str:
    """Generate DBML string."""
    lines = []
    for ent in entities:
        lines.append(f"Table {ent} {{")
        if ent in attributes and attributes[ent]:
            for attr in attributes[ent]:
                lines.append(f"  {attr}")
        else:
            lines.append("  id integer [primary key]")
        lines.append("}")
        lines.append("")

    for rel in relationships:
        lines.append(f"Ref: {rel['from']}.id < {rel['to']}.id")

    return "\n".join(lines).strip()


def _format_sql(entities: List[str], relationships: List[Dict[str, str]], attributes: Dict[str, List[str]]) -> str:
    """Generate simple SQL DDL string."""
    lines = []
    for ent in entities:
        lines.append(f"CREATE TABLE {ent.lower()}s (")
        if ent in attributes and attributes[ent]:
            cols = [f"  {attr}" for attr in attributes[ent]]
            lines.append(",\n".join(cols))
        else:
            lines.append("  id INT PRIMARY KEY")
        lines.append(");")
        lines.append("")

    return "\n".join(lines).strip()


def _format_json(entities: List[str], relationships: List[Dict[str, str]], attributes: Dict[str, List[str]]) -> str:
    """Generate JSON representation of ERD schema."""
    data = {
        "entities": entities,
        "relationships": relationships,
        "attributes": attributes
    }
    return json.dumps(data, indent=2)


def generate_erd(description: str, output_format: str = "mermaid") -> str:
    """
    Generate an ER diagram from description string in specified output format.

    Args:
        description: Text description or schema definition.
        output_format: Output format ('mermaid', 'dbml', 'sql', 'json').

    Returns:
        Formatted ERD string.
    """
    if not description or not description.strip():
        return "erDiagram" if output_format.lower() == "mermaid" else ""

    entities, relationships, attributes = parse_description(description)

    fmt = output_format.lower()
    if fmt == "dbml":
        return _format_dbml(entities, relationships, attributes)
    elif fmt == "sql":
        return _format_sql(entities, relationships, attributes)
    elif fmt == "json":
        return _format_json(entities, relationships, attributes)
    else:
        return _format_mermaid(entities, relationships, attributes)


def parse_schema(description: str) -> Dict[str, Any]:
    """Parse schema description and return dictionary representation."""
    entities, relationships, attributes = parse_description(description)
    return {
        "entities": entities,
        "relationships": relationships,
        "attributes": attributes
    }


def export_erd(description: str, output_format: str = "mermaid", file_path: Optional[str] = None) -> str:
    """
    Generate ERD output and optionally write to file_path.

    Returns:
        Formatted ERD string.
    """
    res = generate_erd(description, output_format=output_format)
    if file_path:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(res)
    return res
