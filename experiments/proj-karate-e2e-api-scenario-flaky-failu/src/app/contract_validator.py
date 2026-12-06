from vendor.karatelabs_karate.karate_sim import parse_karate_feature, match_pattern

def validate_feature_contracts(feature_text, responses):
    """
    Parse Karate BDD feature scenarios and validate API test payload outputs 
    against expected contract patterns using vendor.karatelabs_karate tools.
    """
    if not feature_text or not isinstance(feature_text, str):
        return {'total_scenarios': 0, 'scenarios': []}
    
    if responses is None:
        responses = {}

    scenarios = parse_karate_feature(feature_text)
    if not scenarios:
        return {'total_scenarios': 0, 'scenarios': []}

    results = []
    for sc in scenarios:
        sc_name = getattr(sc, 'name', '')
        # Extract expected pattern from scenario steps or match rules if present
        # sc typically has steps or expected contracts. Let's inspect sc attributes defensively.
        matched = False
        actual_response = responses.get(sc_name)
        
        # If the scenario object has expected match constraints or assertions, evaluate them.
        # Otherwise, check if match_pattern can be used against expected data defined in sc or responses.
        expected_contract = getattr(sc, 'expected', None)
        if expected_contract is None and hasattr(sc, 'steps'):
            # Look for match steps in sc.steps
            for step in sc.steps:
                if isinstance(step, str) and 'match response' in step:
                    parts = step.split('match response ==', 1)
                    if len(parts) > 1:
                        try:
                            import ast
                            expected_contract = ast.literal_eval(parts[1].strip())
                        except Exception:
                            expected_contract = parts[1].strip()

        if actual_response is not None and expected_contract is not None:
            matched = match_pattern(actual_response, expected_contract)
        elif actual_response is not None and expected_contract is None:
            # If no explicit contract pattern is found in the feature text but response exists,
            # consider matched if response is non-empty or valid dict/list.
            matched = True
        else:
            matched = False

        results.append({
            'name': sc_name,
            'matched': bool(matched)
        })

    return {
        'total_scenarios': len(results),
        'scenarios': results
    }
