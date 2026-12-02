"""Parse deployment pipeline PR diffs and summarize modified, added, and removed steps."""

import re
from typing import Any, Dict, List

from vendor.the_pr_agent_pr_agent.pr_agent_sim import parse_git_diff


def _extract_step_text(line: str) -> str:
    """Extract a human-readable step description from a pipeline line.

    Handles common pipeline step markers such as:
      - '# Step 2: Run vulnerability scan'
      - '- name: Run vulnerability scan'
      - 'step: build'
    Falls back to the raw (stripped) line.
    """
    line = line.strip()
    if not line:
        return ""

    # '# Step N: description'
    m = re.match(r"^#\s*Step\s*\d*\s*[:\-]?\s*(.+)$", line, re.IGNORECASE)
    if m:
        return m.group(1).strip()

    # YAML-ish 'name: value'
    m = re.match(r"^\s*-\s*name\s*:\s*(.+)$", line)
    if m:
        return m.group(1).strip()

    # 'step: value'
    m = re.match(r"^\s*step\s*:\s*(.+)$", line)
    if m:
        return m.group(1).strip()

    # Generic 'Step N: description'
    m = re.match(r"^Step\s*\d*\s*[:\-]?\s*(.+)$", line, re.IGNORECASE)
    if m:
        return m.group(1).strip()

    return line


def _is_pipeline_step(line: str) -> bool:
    """Heuristic: does this line represent a pipeline step?"""
    line = line.strip()
    if not line:
        return False
    # Comment-style step markers
    if re.match(r"^#\s*Step\b", line, re.IGNORECASE):
        return True
    # YAML step / name markers
    if re.match(r"^\s*-\s*name\s*:", line):
        return True
    if re.match(r"^\s*step\s*:", line):
        return True
    # Generic 'Step N:'
    if re.match(r"^Step\s*\d*\s*[:\-]", line, re.IGNORECASE):
        return True
    return False


def _iter_diff_lines(diff_data: str):
    """Yield (file_path, line_type, raw_line) tuples from a unified diff.

    line_type is one of: 'add', 'remove', 'context', 'header'.
    We parse the diff manually so we are robust to the exact structure
    returned by the vendor parser, and we always know the file count.
    """
    current_file = None
    for raw in diff_data.splitlines():
        if raw.startswith("--- "):
            # e.g. '--- a/deploy.sh'
            path = raw[4:].strip()
            # strip leading 'a/' or 'b/'
            if path.startswith("a/"):
                path = path[2:]
            elif path.startswith("b/"):
                path = path[2:]
            current_file = path
            yield (current_file, "header", raw)
            continue
        if raw.startswith("+++ "):
            # e.g. '+++ b/deploy.sh'
            path = raw[4:].strip()
            if path.startswith("a/"):
                path = path[2:]
            elif path.startswith("b/"):
                path = path[2:]
            current_file = path
            yield (current_file, "header", raw)
            continue
        if raw.startswith("@@"):
            yield (current_file, "hunk", raw)
            continue
        if raw.startswith("+"):
            yield (current_file, "add", raw[1:])
            continue
        if raw.startswith("-"):
            yield (current_file, "remove", raw[1:])
            continue
        if raw.startswith(" "):
            yield (current_file, "context", raw[1:])
            continue
        # blank or other
        yield (current_file, "other", raw)


def summarize_pipeline_diff(diff_data: str) -> Dict[str, Any]:
    """Summarize a deployment pipeline PR diff.

    Returns a dict with:
      - file_count: number of distinct files touched
      - added_steps: list of step descriptions added
      - removed_steps: list of step descriptions removed
      - modified_steps: list of step descriptions that changed (removed+added)
      - total_additions: count of added step lines
      - total_removals: count of removed step lines
      - files: list of file paths
    """
    files_seen = []
    added_steps: List[str] = []
    removed_steps: List[str] = []
    total_additions = 0
    total_removals = 0

    for file_path, line_type, line in _iter_diff_lines(diff_data):
        if file_path and file_path not in files_seen:
            files_seen.append(file_path)

        if line_type == "add":
            total_additions += 1
            if _is_pipeline_step(line):
                added_steps.append(_extract_step_text(line))
        elif line_type == "remove":
            total_removals += 1
            if _is_pipeline_step(line):
                removed_steps.append(_extract_step_text(line))

    # Detect modified steps: a removed step whose "base" (without the changed
    # portion) matches an added step. Simple heuristic: match by step index
    # prefix if present, otherwise by first token.
    modified_steps: List[str] = []
    remaining_added = list(added_steps)
    for rem in removed_steps:
        rem_base = re.sub(r"\d+", "N", rem)
        for i, add in enumerate(remaining_added):
            add_base = re.sub(r"\d+", "N", add)
            if rem_base == add_base and rem != add:
                modified_steps.append(add)
                remaining_added.pop(i)
                break

    return {
        "file_count": len(files_seen),
        "files": files_seen,
        "added_steps": added_steps,
        "removed_steps": removed_steps,
        "modified_steps": modified_steps,
        "total_additions": total_additions,
        "total_removals": total_removals,
    }
