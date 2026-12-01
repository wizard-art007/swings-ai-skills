import ast


def analyze_flakiness(code: str) -> dict:
    """
    Analyzes test code snippets to identify potential flaky patterns
    (e.g., sleep calls, network dependencies, randomness, time sensitivity).
    
    Returns a structured report dictionary containing identified patterns and metadata.
    """
    patterns = []
    details = []

    if not isinstance(code, str):
        code = str(code) if code is not None else ""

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
                elif any(kw in func_name.lower() for kw in ('random.', 'randint', 'choice', 'uuid4')):
                    desc = f"Randomness call detected: {func_name}"
                    patterns.append(desc)
                    details.append({'type': 'randomness_call', 'name': func_name, 'line': line_no})
                elif any(net in func_name.lower() for net in ('requests.', 'urlopen', 'socket.', 'connect', 'get', 'post')):
                    desc = f"Network call detected: {func_name}"
                    patterns.append(desc)
                    details.append({'type': 'network_call', 'name': func_name, 'line': line_no})

    except Exception:
        # Fallback string matching for non-parseable code snippets
        lines = code.splitlines()
        for idx, line in enumerate(lines, 1):
            line_str = line.lower()
            if 'sleep' in line_str:
                patterns.append(f"Sleep call detected on line {idx}")
                details.append({'type': 'sleep_call', 'name': 'sleep', 'line': idx})
            if any(net in line_str for net in ('requests', 'urllib', 'http', 'socket', 'aiohttp', 'httpx')):
                patterns.append(f"Network dependency detected on line {idx}")
                details.append({'type': 'network_call', 'name': 'network', 'line': idx})
            if any(rnd in line_str for rnd in ('random', 'uuid')):
                patterns.append(f"Randomness detected on line {idx}")
                details.append({'type': 'randomness_call', 'name': 'random', 'line': idx})
            if any(conc in line_str for conc in ('threading', 'multiprocessing', 'concurrent')):
                patterns.append(f"Concurrency detected on line {idx}")
                details.append({'type': 'concurrency_call', 'name': 'concurrency', 'line': idx})

    return {
        'is_flaky': len(patterns) > 0,
        'patterns': patterns,
        'details': details
    }
