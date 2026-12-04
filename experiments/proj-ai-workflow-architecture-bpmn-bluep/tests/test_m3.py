import sys
import json
from pathlib import Path
sys.path.insert(0, 'src')
from app.studio import compile_blueprint

def test_compile_blueprint_bundle(tmp_path):
    workflow_data = {
        "name": "DataIngestAgent",
        "pattern": "chain",
        "steps": [
            "Fetch raw documents",
            "Chunk and embed data",
            "Upsert embeddings to vector store"
        ],
        "actors": ["Crawler", "Embedder", "VectorDB"],
        "interactions": [
            ("Crawler", "Embedder", "Send text batches"),
            ("Embedder", "VectorDB", "Store vectors")
        ]
    }
    output_dir = tmp_path / "bundle"
    manifest = compile_blueprint(workflow_data, output_dir)

    assert output_dir.exists()
    assert (output_dir / "process.bpmn").is_file()
    assert (output_dir / "interactions.puml").is_file()
    assert (output_dir / "architecture.mmd").is_file()
    assert (output_dir / "manifest.json").is_file()

    assert manifest["name"] == "DataIngestAgent"
    assert "kroki_urls" in manifest
    assert "mermaid" in manifest["kroki_urls"]
    assert "https://kroki.io/" in manifest["kroki_urls"]["mermaid"]