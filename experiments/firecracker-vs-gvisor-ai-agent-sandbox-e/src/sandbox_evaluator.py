from vendor.deepset_ai_haystack.agent_prompt_router import route_prompt
from vendor.affaan_m_ecc.agent_memory_summarizer import summarize_trace

class SandboxEvaluator:
    """Simulates and compares Firecracker vs gVisor sandbox metrics for AI agents."""

    def __init__(self):
        # Baseline simulation metrics
        self.firecracker_metrics = {
            "startup_latency_ms": 120,
            "memory_overhead_mb": 5,
            "isolation_level": "Hardware (KVM MicroVM)",
            "kernel_sharing": "None (Dedicated Kernel)"
        }
        self.gvisor_metrics = {
            "startup_latency_ms": 25,
            "memory_overhead_mb": 15,
            "isolation_level": "User-space Kernel Interception",
            "kernel_sharing": "Shared Host Kernel (Sentry)"
        }

    def evaluate_workload(self, prompt: str) -> dict:
        """Route prompt workload and recommend optimal sandbox architecture."""
        route_res = route_prompt(prompt)
        
        # Handle dict or string return safely based on vendor contract
        routed_type = ""
        if isinstance(route_res, dict):
            routed_type = str(route_res.get("destination", route_res.get("route", "general")))
        else:
            routed_type = str(route_res)

        # Determine recommendation
        if "code" in routed_type.lower() or "exec" in routed_type.lower() or "tool" in routed_type.lower():
            recommended = "Firecracker"
            reason = "High-risk code execution benefits from hardware-level KVM isolation."
        else:
            recommended = "gVisor"
            reason = "Standard agent operations benefit from low startup latency and user-space isolation."

        return {
            "prompt": prompt,
            "routed_category": routed_type,
            "recommended_sandbox": recommended,
            "reason": reason,
            "firecracker": self.firecracker_metrics,
            "gvisor": self.gvisor_metrics
        }

    def simulate_execution(self, steps: list) -> dict:
        """Summarize trace using vendor summarizer and compare sandbox overheads."""
        # Ensure trace items match vendor expectation (list of dicts with 'step' key)
        formatted_steps = []
        for s in steps:
            if isinstance(s, dict):
                formatted_steps.append(s)
            else:
                formatted_steps.append({"step": str(s)})

        summary = summarize_trace(formatted_steps)

        return {
            "trace_summary": summary,
            "step_count": len(steps),
            "firecracker_overhead": self.firecracker_metrics["memory_overhead_mb"] * len(steps),
            "gvisor_overhead": self.gvisor_metrics["memory_overhead_mb"] * len(steps)
        }
