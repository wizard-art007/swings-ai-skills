"""
AI API Monthly Cost Capper
Monitors, records, and caps AI API expenditures across providers within free limits.
Integrates vendor skill for generating architecture and workflow diagrams.
"""

import os
import json
import argparse
from datetime import datetime
from typing import Dict, Any, List, Optional

from vendor.ahmadhassan_bted_openheart.openheart_helper import text_to_diagram, get_kroki_url


DEFAULT_PRICING: Dict[str, Dict[str, float]] = {
    "gpt-4o": {"input": 0.005 / 1000, "output": 0.015 / 1000},
    "claude-3-5-sonnet": {"input": 0.003 / 1000, "output": 0.015 / 1000},
    "gemini-1.5-pro": {"input": 0.00125 / 1000, "output": 0.005 / 1000},
}


class CostCapper:
    def __init__(self, ledger_path: str = "ai_ledger.json", monthly_limit: float = 50.0):
        self.ledger_path = ledger_path
        self.monthly_limit = monthly_limit
        self.pricing = DEFAULT_PRICING
        self._ensure_ledger()

    def _ensure_ledger(self) -> None:
        if not os.path.exists(self.ledger_path):
            self._save_ledger({"records": [], "budget_cap": self.monthly_limit})

    def _load_ledger(self) -> Dict[str, Any]:
        if not os.path.exists(self.ledger_path):
            return {"records": [], "budget_cap": self.monthly_limit}
        with open(self.ledger_path, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return {"records": [], "budget_cap": self.monthly_limit}

    def _save_ledger(self, data: Dict[str, Any]) -> None:
        with open(self.ledger_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        rates = self.pricing.get(model, {"input": 0.002 / 1000, "output": 0.002 / 1000})
        return (input_tokens * rates["input"]) + (output_tokens * rates["output"])

    def get_current_month_spend(self) -> float:
        ledger = self._load_ledger()
        current_month = datetime.utcnow().strftime("%Y-%m")
        total = 0.0
        for record in ledger.get("records", []):
            if record.get("timestamp", "").startswith(current_month):
                total += record.get("cost", 0.0)
        return total

    def check_cap(self) -> bool:
        spend = self.get_current_month_spend()
        return spend >= self.monthly_limit

    def record_usage(self, model: str, input_tokens: int, output_tokens: int) -> Dict[str, Any]:
        if self.check_cap():
            raise PermissionError(f"Monthly budget cap of ${self.monthly_limit:.2f} reached. API calls blocked.")

        cost = self.calculate_cost(model, input_tokens, output_tokens)
        record = {
            "timestamp": datetime.utcnow().isoformat(),
            "model": model,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "cost": cost
        }

        ledger = self._load_ledger()
        ledger.setdefault("records", []).append(record)
        self._save_ledger(ledger)
        return record

    def generate_architecture_diagram(self) -> str:
        """Uses vendor openheart_helper skill to generate system diagram."""
        description = "Client API Call -> Cost Capper Ledger -> Check Monthly Budget -> Circuit Breaker Active"
        diagram_code = text_to_diagram(description, diagram_type="sequence")
        return get_kroki_url(diagram_code, format_type="svg")


def main() -> None:
    parser = argparse.ArgumentParser(description="AI API Monthly Cost Capper")
    parser.add_argument("--ledger", default="ai_ledger.json", help="Path to ledger file")
    parser.add_argument("--limit", type=float, default=50.0, help="Monthly limit in USD")
    parser.add_argument("--model", default="gpt-4o", help="Model name")
    parser.add_argument("--in-tokens", type=int, default=1000, help="Input token count")
    parser.add_argument("--out-tokens", type=int, default=500, help="Output token count")
    parser.add_argument("--diagram", action="store_true", help="Generate Kroki architecture diagram URL")

    args = parser.parse_args()
    capper = CostCapper(ledger_path=args.ledger, monthly_limit=args.limit)

    if args.diagram:
        url = capper.generate_architecture_diagram()
        print(f"Architecture Diagram URL: {url}")
        return

    try:
        record = capper.record_usage(args.model, args.in_tokens, args.out_tokens)
        spend = capper.get_current_month_spend()
        print(f"Recorded call. Cost: ${record['cost']:.4f}. Current Month Spend: ${spend:.4f} / ${args.limit:.2f}")
    except PermissionError as e:
        print(f"BLOCKED: {e}")


if __name__ == "__main__":
    main()
