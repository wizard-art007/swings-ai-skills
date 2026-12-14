# AI API Monthly Cost Capper

A lightweight single-file Python utility to track, forecast, and enforce hard monthly spending caps on multi-vendor AI APIs (OpenAI, Anthropic, Gemini, etc.).

## How It Works
1. **Usage Ledger (`ai_ledger.json`)**: Logs each API call with token counts and calculated cost based on configurable per-model pricing.
2. **Budget Monitoring & Tripping**: Calculates projected monthly spend and checks against a user-defined threshold.
3. **Guard Rail Action**: When the cap is reached or exceeded, a circuit breaker blocks outgoing requests or alerts the user, preventing runaway cloud bills.
4. **Diagram Generation Integration**: Uses the `ahmadhassan_bted_openheart` vendor skill to automatically generate a Mermaid architecture and spending workflow diagram for visual reporting.

## Skill Tool Used
- **`vendor.ahmadhassan_bted_openheart.openheart_helper`**: Used to generate and encode Mermaid diagram syntax representing the cost tracking and circuit breaker flow, verifying the system architecture dynamically.

## How to Run
```bash
python src/cost_capper.py --usage "gpt-4o" 50000 20000
pytest tests/
```

## What Was Learned
- Simple offline JSON-backed ledgers provide reliable transactional limits without external databases.
- Integrating vendor diagram helpers directly into utility reporting bridges operational data logs with visual system documentation cleanly.
