"""
Huey Diagram Helper

Turns text descriptions of Huey task queue workflows into Mermaid or PlantUML
diagram source code, and provides a utility to render them via Kroki.
"""

import argparse
import sys
import requests


def parse_description(description: str) -> dict:
    """Extract key task queue components from a text description."""
    desc_lower = description.lower()

    # Determine broker type
    if "postgres" in desc_lower:
        broker = "PostgresHuey (PostgreSQL)"
    elif "sqlite" in desc_lower:
        broker = "SqliteHuey (SQLite)"
    elif "file" in desc_lower:
        broker = "FileHuey (File System)"
    elif "memory" in desc_lower:
        broker = "MemoryHuey (In-Memory)"
    else:
        broker = "RedisHuey (Redis)"

    # Determine execution model / worker type
    if "greenlet" in desc_lower:
        worker_type = "Consumer (Greenlet)"
    elif "thread" in desc_lower:
        worker_type = "Consumer (Threaded)"
    else:
        worker_type = "Consumer (Multi-process)"

    # Identify tasks and capabilities
    tasks = []
    if "periodic" in desc_lower or "crontab" in desc_lower or "nightly" in desc_lower:
        tasks.append("Periodic Task (Crontab)")
    if "retry" in desc_lower or "flaky" in desc_lower or "fail" in desc_lower:
        tasks.append("Retryable Task")
    if "pipeline" in desc_lower or "chain" in desc_lower or "chord" in desc_lower:
        tasks.append("Task Pipeline / Chain")

    if not tasks:
        tasks.append("Standard Task")

    has_results = "result" in desc_lower or "store" in desc_lower or "return" in desc_lower or True

    return {
        "broker": broker,
        "worker_type": worker_type,
        "tasks": tasks,
        "has_results": has_results,
        "raw_description": description,
    }


def generate_mermaid(parsed: dict) -> str:
    """Generate Mermaid flowchart source code."""
    lines = ["graph TD"]
    lines.append('    App["Client / App"] -->|Enqueue Task| Broker["{}"]'.format(parsed["broker"]))
    lines.append('    Broker -->|Fetch Task| Consumer["Huey {}"]'.format(parsed["worker_type"]))

    for idx, task in enumerate(parsed["tasks"], 1):
        task_id = f"Task{idx}"
        lines.append(f'    Consumer -->|Execute| {task_id}["{task}"]')

    if parsed["has_results"]:
        lines.append('    Consumer -->|Store Result| Results["Result Storage"]')

    return "\n".join(lines)


def generate_plantuml(parsed: dict) -> str:
    """Generate PlantUML component diagram source code."""
    lines = [
        "@startuml",
        "skinparam componentStyle rectangle",
        'node "Publisher" {\n  [Client App] as App\n}',
        f'database "{parsed["broker"]}" {{\n  [Queue Storage] as Broker\n}}',
        f'node "Huey Worker" {{\n  [{parsed["worker_type"]}] as Consumer\n}}',
        "App -> Broker : Enqueue Task",
        "Broker -> Consumer : Fetch Task",
    ]

    for idx, task in enumerate(parsed["tasks"], 1):
        task_id = f"Task{idx}"
        lines.append(f'node "{task}" {{\n  [Execution Unit {idx}] as {task_id}\n}}')
        lines.append(f"Consumer -> {task_id} : Execute")

    if parsed["has_results"]:
        lines.append('database "Result Store" {\n  [Task Results] as Results\n}')
        lines.append("Consumer -> Results : Store Result")

    lines.append("@enduml")
    return "\n".join(lines)


def generate_diagram_source(description: str, diagram_type: str = "mermaid") -> str:
    """Generate diagram source code for Huey task queue given a description."""
    parsed = parse_description(description)
    dt = diagram_type.lower()
    if dt == "mermaid":
        return generate_mermaid(parsed)
    elif dt in ("plantuml", "puml"):
        return generate_plantuml(parsed)
    else:
        raise ValueError(f"Unsupported diagram type: {diagram_type}. Choose 'mermaid' or 'plantuml'.")


def render_diagram(
    diagram_source: str,
    diagram_type: str = "mermaid",
    output_format: str = "svg",
    kroki_url: str = "https://kroki.io",
) -> bytes:
    """Render diagram source to binary image/svg content using Kroki service."""
    url = f"{kroki_url.rstrip('/')}/{diagram_type.lower()}/{output_format.lower()}"
    headers = {"Content-Type": "text/plain; charset=utf-8"}
    response = requests.post(url, data=diagram_source.encode("utf-8"), headers=headers, timeout=10)
    response.raise_for_status()
    return response.content


def main():
    parser = argparse.ArgumentParser(description="Generate diagram source for Huey task workflows.")
    parser.add_argument("description", type=str, help="Short text description of the Huey setup")
    parser.add_argument("--type", choices=["mermaid", "plantuml"], default="mermaid", help="Diagram engine type")
    args = parser.parse_args()

    source = generate_diagram_source(args.description, args.type)
    print(source)


if __name__ == "__main__":
    main()
