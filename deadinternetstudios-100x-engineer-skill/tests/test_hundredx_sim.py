"""
Tests for scripts/hundredx_sim.py
"""

import sys
import pytest

sys.path.insert(0, "scripts")

from hundredx_sim import (
    VerificationBlock,
    ContractSpec,
    HundredXEngine,
    VerificationResult,
    generate_edge_cases_numbers,
    generate_edge_cases_strings,
)


def test_block_verification_pass():
    def double(x: int) -> int:
        return x * 2

    block = VerificationBlock("double_block", double)
    block.add_precondition("x must be positive", lambda x: x > 0)
    block.add_postcondition("output is strictly greater than input", lambda res, x: res > x)
    block.add_invariant("result is even", lambda res: res % 2 == 0)

    engine = HundredXEngine()
    engine.register_block(block)

    test_cases = [((5,), {}), ((10,), {})]
    result = engine.verify_block("double_block", test_cases)

    assert result.passed is True
    assert result.tests_run == 2
    assert len(result.failures) == 0
    assert "PASSED" in result.summary()


def test_precondition_failure():
    def increment(x: int) -> int:
        return x + 1

    block = VerificationBlock("inc_block", increment)
    block.add_precondition("x must be positive", lambda x: x > 0)

    engine = HundredXEngine()
    engine.register_block(block)

    # Trigger precondition failure with -5
    test_cases = [((-5,), {})]
    result = engine.verify_block("inc_block", test_cases)

    assert result.passed is False
    assert len(result.failures) == 1
    assert result.failures[0].property_type == "requires"
    assert result.failures[0].property_name == "x must be positive"
    assert "FAILED" in result.summary()


def test_postcondition_failure():
    def faulty_increment(x: int) -> int:
        return x - 1  # Intentionally wrong logic

    block = VerificationBlock("faulty_block", faulty_increment)
    block.add_postcondition("result > x", lambda res, x: res > x)

    engine = HundredXEngine()
    engine.register_block(block)

    test_cases = [((5,), {})]
    result = engine.verify_block("faulty_block", test_cases)

    assert result.passed is False
    assert len(result.failures) == 1
    assert result.failures[0].property_type == "ensures"
    assert result.failures[0].property_name == "result > x"


def test_invariant_failure():
    def returns_float(x: int) -> float:
        return float(x + 1)

    block = VerificationBlock("float_block", returns_float)
    block.add_invariant("result must be int", lambda res: isinstance(res, int))

    engine = HundredXEngine()
    engine.register_block(block)

    test_cases = [((3,), {})]
    result = engine.verify_block("float_block", test_cases)

    assert result.passed is False
    assert len(result.failures) == 1
    assert result.failures[0].property_type == "invariant"


def test_pipeline_composition_and_verification():
    def sanitize(text: str) -> str:
        return text.strip()

    def capitalize(text: str) -> str:
        return text.upper()

    block1 = VerificationBlock("sanitize", sanitize)
    block1.add_precondition("input is string", lambda s: isinstance(s, str))
    block1.add_postcondition("no leading/trailing spaces", lambda res, s: res == res.strip())

    block2 = VerificationBlock("capitalize", capitalize)
    block2.add_precondition("input is string", lambda s: isinstance(s, str))
    block2.add_postcondition("is uppercase", lambda res, s: res == res.upper())

    engine = HundredXEngine()
    engine.register_block(block1)
    engine.register_block(block2)

    inputs = [(("  hello world  ",), {})]
    success, outputs, err = engine.compose_and_verify(["sanitize", "capitalize"], inputs)

    assert success is True
    assert err is None
    assert len(outputs) == 1
    assert outputs[0] == ["hello world", "HELLO WORLD"]


def test_pipeline_failure_propagation():
    def step1(x: int) -> int:
        return x + 1

    def step2(x: int) -> int:
        return -x  # Produces negative

    block1 = VerificationBlock("step1", step1)

    block2 = VerificationBlock("step2", step2)
    block2.add_postcondition("result is non-negative", lambda res, x: res >= 0)

    engine = HundredXEngine()
    engine.register_block(block1)
    engine.register_block(block2)

    inputs = [((5,), {})]
    success, outputs, err = engine.compose_and_verify(["step1", "step2"], inputs)

    assert success is False
    assert "failed check 'result is non-negative'" in err


def test_edge_case_generators():
    num_cases = generate_edge_cases_numbers()
    assert 0 in num_cases
    assert -100 in num_cases
    assert len(num_cases) > 5

    str_cases = generate_edge_cases_strings()
    assert "" in str_cases
    assert "hello world" in str_cases
    assert len(str_cases) > 5


def test_unregistered_block_error():
    engine = HundredXEngine()
    with pytest.raises(KeyError):
        engine.verify_block("missing_block", [((1,), {})])
