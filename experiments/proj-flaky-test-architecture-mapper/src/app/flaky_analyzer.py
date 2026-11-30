import ast


def analyze_flakiness(code: str) -> dict:
    """
    Analyzes test code snippets to identify potential flaky patterns
    (e.g., sleep calls, network dependencies, randomness, time sensitivity).
    
    Returns a structured report dictionary containing identified patterns and metadata.
    """
    patterns = []
    details = []

    try:
        tree = ast.parse(code)

        for node in ast.walk(tree):
            line_no = getattr(node, 'lineno', None)

            # Check import declarations
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names = []
                if isinstance(node, ast.Import):
                    names = [alias.name for alias in node.names]
                else:
                    names = [node.module or '']
                for name in names:
                    if any(net in name for net in ('requests', 'urllib', 'http', 'socket', 'aiohttp', 'httpx')):
                        desc = f"Network dependency import detected: {name}"
                        patterns.append(desc)
                        details.append({'type': 'network_import', 'name': name, 'line': line_no})
                    elif any(conc in name for conc in ('threading', 'multiprocessing', 'concurrent')):
                        desc = f"Concurrency import detected: {name}"
                        patterns.append(desc)
                        details.append({'type': 'concurrency_import', 'name': name, 'line': line_no})
                    elif any(rnd in name for rnd in ('random', 'uuid')):
                        desc = f"Randomness import detected: {name}"
                        patterns.append(desc)
                        details.append({'type': 'randomness_import', 'name': name, 'line': line_no})

            # Check function call expressions
            elif isinstance(node, ast.Call):
                func_name = ""
                if isinstance(node.func, ast.Name):
                    func_name = node.func.id
                elif isinstance(node.func, ast.Attribute):
                    val_parts = []
                    curr = node.func.value
                    while isinstance(curr, ast.Attribute):
                        val_parts.append(curr.attr)
                        curr = curr.value
                    if isinstance(curr, ast.Name):
                        val_parts.append(curr.id)
                    val_parts.reverse()
                    val_parts.append(node.func.attr)
                    func_name = ".".join(val_parts)

                if 'sleep' in func_name.lower():
                    desc = f"Sleep call detected: {func_name}"
                    patterns.append(desc)
                    details.append({'type': 'sleep_call', 'name': func_name, 'line': line_no})
                elif any(kw in func_name.lower() for kw in ('datetime.now', 'datetime.utcnow', 'time.time')):
                    desc = f"Time-sensitive call detected: {func_name}"
                    patterns.append(desc)
                    details.append({'type': 'time_sensitivity', 'name': func_name, 'line': line_no})
                elif any(kw in func_name.lower() for kw in ('random.random', 'random.randint', 'random.choice', 'uuid.uuid4')):
                    desc = f"Randomness call detected: {func_name}"
                    patterns.append(desc)
                    details.append({'type': 'randomness_call', 'name': func_name, 'line': line_no})
                elif any(net in func_name.lower() for net in ('requests.', 'urlopen', 'socket.', 'connect')):
                    desc = f"Network call detected: {func_name}"
                    patterns.append(desc)
                    details.append({'type': 'network_call', 'name': func_name, 'line': line_no})

    except Exception:
        # Fallback regex/string matching for non-parseable code snippets
        lines = code.splitlines()
        for idx, line in enumerate(lines, 1):
            if 'sleep' in line.lower():
                patterns.append(f"Sleep pattern found in line {idx}")
                details.append({'type': 'sleep_call', 'line': idx, 'raw': line.strip()})
            if any(net in line.lower() for net in ('requests', 'urllib', 'socket', 'http.client')):
                patterns.append(f"Network pattern found in line {idx}")
                details.append({'type': 'network_dependency', 'line': idx, 'raw': line.strip()})

    # Deduplicate patterns list preserving order
    unique_patterns = []
    for p in patterns:
        if p not in unique_patterns:
            unique_patterns.append(p)

    return {
        'patterns': unique_patterns,
        'details': details,
        'is_flaky': len(unique_patterns) > 0,
        'flaky_score': min(1.0, round(len(unique_patterns) * 0.25, 2))
    }
