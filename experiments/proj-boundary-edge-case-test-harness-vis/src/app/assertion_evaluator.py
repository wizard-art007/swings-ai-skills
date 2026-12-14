from vendor.devexpress_testcafe.testcafe_sim import expect


def _assert_equals(actual, expected) -> bool:
    """Evaluate equality using TestCafe expect wrapper with fallback safeguards."""
    tool_passed = True
    try:
        exp_obj = expect(actual)
        method_found = False
        for method_name in ["eql", "eq", "equal", "equals", "to_equal", "is_equal"]:
            if hasattr(exp_obj, method_name) and callable(getattr(exp_obj, method_name)):
                method_found = True
                res = getattr(exp_obj, method_name)(expected)
                if res is False:
                    tool_passed = False
                elif hasattr(res, "passed") and res.passed is False:
                    tool_passed = False
                elif hasattr(res, "ok") and res.ok is False:
                    tool_passed = False
                break
        if not method_found:
            if callable(exp_obj):
                res = exp_obj(expected)
                if res is False:
                    tool_passed = False
    except Exception:
        tool_passed = False

    py_passed = (actual == expected)
    return tool_passed and py_passed


def _extract_actual_expected(case: dict):
    """Extract actual and expected values from case dictionary."""
    if not isinstance(case, dict):
        return None, None

    pairs = [
        ("actual_status", "expected_status"),
        ("actual", "expected"),
        ("actual_value", "expected_value"),
        ("actual_code", "expected_code"),
        ("actual_result", "expected_result"),
        ("actual_output", "expected_output"),
        ("actual_response", "expected_response"),
    ]
    for act_key, exp_key in pairs:
        if act_key in case and exp_key in case:
            return case[act_key], case[exp_key]

    act_val, exp_val = None, None
    has_act, has_exp = False, False
    for k, v in case.items():
        if k.startswith("actual"):
            act_val = v
            has_act = True
        elif k.startswith("expected"):
            exp_val = v
            has_exp = True

    if has_act and has_exp:
        return act_val, exp_val

    if "status" in case and "expected_status" in case:
        return case["status"], case["expected_status"]

    if "result" in case and "expected" in case:
        return case["result"], case["expected"]

    return None, None


def evaluate_payload_assertions(cases=None) -> dict:
    """
    Evaluate boundary payload execution results against expected outcomes using TestCafe fluent assertion wrappers.

    :param cases: List of case dictionaries or a container dict containing test cases.
    :return: Summary dictionary containing 'total', 'passed', and 'failed' counts.
    """
    if cases is None:
        raw_cases = []
    elif isinstance(cases, dict):
        if "cases" in cases and isinstance(cases["cases"], list):
            raw_cases = cases["cases"]
        elif "matrix" in cases and isinstance(cases["matrix"], list):
            raw_cases = cases["matrix"]
        elif "payloads" in cases and isinstance(cases["payloads"], list):
            raw_cases = cases["payloads"]
        else:
            raw_cases = [cases]
    elif isinstance(cases, (list, tuple)):
        raw_cases = list(cases)
    else:
        raw_cases = []

    total = 0
    passed = 0
    failed = 0
    details = []

    for item in raw_cases:
        if not isinstance(item, dict):
            continue

        total += 1
        is_passed = False

        if "passed" in item and isinstance(item["passed"], bool):
            is_passed = item["passed"]
        else:
            act_val, exp_val = _extract_actual_expected(item)
            if act_val is not None or exp_val is not None:
                is_passed = _assert_equals(act_val, exp_val)
            else:
                if "error" in item or "exception" in item or item.get("failed") is True:
                    is_passed = False
                else:
                    is_passed = True

        if is_passed:
            passed += 1
        else:
            failed += 1

        case_detail = dict(item)
        case_detail["eval_passed"] = is_passed
        details.append(case_detail)

    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "details": details,
        "results": details,
    }
