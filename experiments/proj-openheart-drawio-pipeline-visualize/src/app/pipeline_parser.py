import re

def parse_pipeline(description: str) -> dict:
    """
    Parses text descriptions of deployment and publish pipelines into structured stage representations.
    Example: 'Stage 1: Build -> Stage 2: Test -> Stage 3: Publish'
    """
    if not isinstance(description, str):
        return {"stages": []}

    # Split by common pipeline separators like '->', '-->', or comma/newline if needed
    # First, let's normalize or split by '->' or similar arrows
    raw_stages = re.split(r'\s*(?:->|-->)\s*', description)
    
    stages = []
    for idx, raw in enumerate(raw_stages):
        raw = raw.strip()
        if not raw:
            continue
            
        # Try to extract stage name / number
        # e.g. "Stage 1: Build" or "Build"
        match = re.match(r'^(?:Stage\s*(\d+)[:\s-]*)?(.*)$', raw, re.IGNORECASE)
        if match:
            num_str, name = match.groups()
            stage_num = int(num_str) if num_str else (idx + 1)
            stage_name = name.strip() or f"Stage {stage_num}"
        else:
            stage_num = idx + 1
            stage_name = raw

        stages.append({
            "id": stage_num,
            "name": stage_name,
            "raw": raw
        })

    return {
        "stages": stages
    }
