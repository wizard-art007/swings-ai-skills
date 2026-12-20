"""Sandbox pre-flight checks and diagnostic reporting.

Integrates vendor diagram helpers to generate visual diagnostic graphs
of pre-flight check outcomes and failure pathways.
"""

import os
import sys
from vendor.yizhiyanhua_ai_fireworks_tech_graph.diagram_helper import (
    parse_text_description,
    build_pattern_spec,
    to_mermaid,
)


class SandboxDiagnostics:
    def __init__(self, sandbox_root="."):
        self.sandbox_root = os.path.abspath(sandbox_root)

    def check_file_system_permissions(self):
        """Verify that sandbox directory is accessible and check write restrictions."""
        try:
            readable = os.access(self.sandbox_root, os.R_OK)
            writable = os.access(self.sandbox_root, os.W_OK)
            return {
                "check": "file_system_permissions",
                "status": "PASS" if readable else "FAIL",
                "details": f"Readable: {readable}, Writable: {writable}",
            }
        except Exception as e:
            return {
                "check": "file_system_permissions",
                "status": "FAIL",
                "details": str(e),
            }

    def check_environment_constraints(self):
        """Check for forbidden execution modules or risky environment variables."""
        forbidden_vars = ["EXEC_MODE", "UNRESTRICTED_ROOT"]
        detected = [var for var in forbidden_vars if os.environ.get(var)]
        if detected:
            return {
                "check": "environment_constraints",
                "status": "FAIL",
                "details": f"Forbidden variables detected: {detected}",
            }
        return {
            "check": "environment_constraints",
            "status": "PASS",
            "details": "No risky environment constraints detected.",
        }

    def run_preflight(self):
        """Execute all pre-flight diagnostic checks."""
        results = [
            self.check_file_system_permissions(),
            self.check_environment_constraints(),
        ]
        all_passed = all(r["status"] == "PASS" for r in results)
        return {"passed": all_passed, "results": results}

    def generate_diagnostic_graph(self, preflight_report):
        """Generate a Mermaid flowchart using vendor diagram helper based on preflight report."""
        checks = preflight_report.get("results", [])
        lines = ["PreflightStart -> PermissionsCheck", "PermissionsCheck -> EnvCheck"]
        for c in checks:
            status = c["status"]
            name = c["check"]
            if status != "PASS":
                lines.append(f"{name} -> FailureState")
            else:
                lines.append(f"{name} -> SuccessState")

        desc = "\n".join(lines)
        graph_spec = parse_text_description(desc)
        mermaid_markup = to_mermaid(graph_spec, style="default", direction="TD")
        return mermaid_markup
