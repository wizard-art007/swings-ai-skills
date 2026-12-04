import json
import sys
from pathlib import Path

sys.path.insert(0, 'src')
from app.studio import compile_blueprint, make_kroki_url
from app.workflow_parser import WorkflowSpec


def test_compile_blueprint_with_spec_object(tmp_path):
    spec = WorkflowSpec(
        name="CustomAgent",
        pattern="evaluator_optimizer",
        steps=["Evaluate", "Optimize"],
        actors=["Evaluator", "Optimizer"],
        interactions=[("Evaluator", "Optimizer", "Send feedback")]
    )
    bundle_dir = tmp_path / "spec_bundle"
    manifest = compile_blueprint(spec, bundle_dir)

    assert bundle_dir.exists()
    assert (bundle_dir / "process.bpmn").is_file()
    assert (bundle_dir / "interactions.puml").is_file()
    assert (bundle_dir / "architecture.mmd").is_file()
    assert (bundle_dir / "manifest.json").is_file()

    assert manifest["name"] == "CustomAgent"
    assert manifest["pattern"] == "evaluator_optimizer"
    assert "kroki_urls" in manifest
    assert manifest["kroki_urls"]["mermaid"].startswith("https://kroki.io/mermaid/svg/")
    assert manifest["kroki_urls"]["plantuml"].startswith("https://kroki.io/plantuml/svg/")
    assert manifest["kroki_urls"]["bpmn"].startswith("https://kroki.io/bpmn/svg/")

    # Read back manifest.json
    with open(bundle_dir / "manifest.json", "r", encoding="utf-8") as f:
        read_manifest = json.load(f)
    assert read_manifest["name"] == "CustomAgent"


def test_compile_blueprint_empty_input(tmp_path):
    bundle_dir = str(tmp_path / "empty_bundle")
    manifest = compile_blueprint({}, bundle_dir)
    p = Path(bundle_dir)
    assert p.exists()
    assert (p / "manifest.json").is_file()
    assert "name" in manifest
    assert "kroki_urls" in manifest


def test_make_kroki_url_direct():
    url = make_kroki_url("graph TD; A-->B;", "mermaid", "svg")
    assert url.startswith("https://kroki.io/mermaid/svg/")
