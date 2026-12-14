"""
hundredx_sim.py - Offline Python simulator for 100x Engineer verification workflows.

Applies formal verification principles (contract checks, preconditions, postconditions,
invariants, and pipeline composition verification) to modular code blocks.
"""

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple


@dataclass
class ContractSpec:
    """Defines formal specifications and contracts for a module or function."""
    requires: List[Tuple[str, Callable[..., bool]]] = field(default_factory=list)
    ensures: List[Tuple[str, Callable[..., bool]]] = field(default_factory=list)
    invariants: List[Tuple[str, Callable[[Any], bool]]] = field(default_factory=list)


@dataclass
class FailureDetail:
    """Detailed record of a contract verification failure."""
    property_name: str
    property_type: str  # 'requires', 'ensures', 'invariant', 'exception'
    inputs: Any
    output: Any = None
    error_message: str = ""


@dataclass
class VerificationResult:
    """Result summary of verifying a block against its contracts and test cases."""
    block_name: str
    passed: bool
    tests_run: int
    failures: List[FailureDetail] = field(default_factory=list)

    def summary(self) -> str:
        if self.passed:
            return f"Block '{self.block_name}': PASSED ({self.tests_run} cases verified)"
        return f"Block '{self.block_name}': FAILED ({len(self.failures)}/{self.tests_run} failed)"


class VerificationBlock:
    """A small verified unit of work with attached formal contracts."""

    def __init__(
        self,
        name: str,
        func: Callable[..., Any],
        contract: Optional[ContractSpec] = None,
    ):
        self.name = name
        self.func = func
        self.contract = contract or ContractSpec()

    def add_precondition(self, description: str, predicate: Callable[..., bool]) -> "VerificationBlock":
        self.contract.requires.append((description, predicate))
        return self

    def add_postcondition(self, description: str, predicate: Callable[..., bool]) -> "VerificationBlock":
        self.contract.ensures.append((description, predicate))
        return self

    def add_invariant(self, description: str, predicate: Callable[[Any], bool]) -> "VerificationBlock":
        self.contract.invariants.append((description, predicate))
        return self


class HundredXEngine:
    """Engine for verifying individual blocks and composed pipelines."""

    def __init__(self):
        self.blocks: Dict[str, VerificationBlock] = {}

    def register_block(self, block: VerificationBlock) -> None:
        self.blocks[block.name] = block

    def verify_block(
        self,
        block_name: str,
        test_inputs: List[Tuple[Tuple[Any, ...], Dict[str, Any]]]
    ) -> VerificationResult:
        if block_name not in self.blocks:
            raise KeyError(f"Block '{block_name}' not registered")

        block = self.blocks[block_name]
        failures: List[FailureDetail] = []
        tests_run = len(test_inputs)

        for args, kwargs in test_inputs:
            # 1. Verify Preconditions (Requires)
            pre_failed = False
            for desc, req in block.contract.requires:
                try:
                    if not req(*args, **kwargs):
                        failures.append(FailureDetail(
                            property_name=desc,
                            property_type="requires",
                            inputs=(args, kwargs),
                            error_message="Precondition contract failed"
                        ))
                        pre_failed = True
                        break
                except Exception as ex:
                    failures.append(FailureDetail(
                        property_name=desc,
                        property_type="requires",
                        inputs=(args, kwargs),
                        error_message=f"Precondition check raised exception: {ex}"
                    ))
                    pre_failed = True
                    break

            if pre_failed:
                continue

            # 2. Execute block function
            try:
                result = block.func(*args, **kwargs)
            except Exception as ex:
                failures.append(FailureDetail(
                    property_name="execution",
                    property_type="exception",
                    inputs=(args, kwargs),
                    error_message=f"Execution raised exception: {ex}"
                ))
                continue

            # 3. Verify Postconditions (Ensures)
            for desc, ens in block.contract.ensures:
                try:
                    if not ens(result, *args, **kwargs):
                        failures.append(FailureDetail(
                            property_name=desc,
                            property_type="ensures",
                            inputs=(args, kwargs),
                            output=result,
                            error_message="Postcondition contract failed"
                        ))
                except Exception as ex:
                    failures.append(FailureDetail(
                        property_name=desc,
                        property_type="ensures",
                        inputs=(args, kwargs),
                        output=result,
                        error_message=f"Postcondition check raised exception: {ex}"
                    ))

            # 4. Verify Invariants on Result State
            for desc, inv in block.contract.invariants:
                try:
                    if not inv(result):
                        failures.append(FailureDetail(
                            property_name=desc,
                            property_type="invariant",
                            inputs=(args, kwargs),
                            output=result,
                            error_message="Invariant contract failed"
                        ))
                except Exception as ex:
                    failures.append(FailureDetail(
                        property_name=desc,
                        property_type="invariant",
                        inputs=(args, kwargs),
                        output=result,
                        error_message=f"Invariant check raised exception: {ex}"
                    ))

        passed = len(failures) == 0
        return VerificationResult(
            block_name=block_name,
            passed=passed,
            tests_run=tests_run,
            failures=failures
        )

    def compose_and_verify(
        self,
        pipeline: List[str],
        initial_inputs: List[Tuple[Tuple[Any, ...], Dict[str, Any]]]
    ) -> Tuple[bool, List[List[Any]], Optional[str]]:
        """
        Executes and verifies a sequence of blocks step-by-step.
        Returns (success, pipeline_results, error_message).
        """
        all_pipeline_results = []

        for args, kwargs in initial_inputs:
            current_val = args[0] if args else None
            step_outputs = []

            for block_name in pipeline:
                if block_name not in self.blocks:
                    return False, all_pipeline_results, f"Block '{block_name}' not found"

                block = self.blocks[block_name]
                step_args = (current_val,)

                res = self.verify_block(block_name, [(step_args, {})])
                if not res.passed:
                    err = res.failures[0].error_message
                    prop = res.failures[0].property_name
                    return False, all_pipeline_results, f"Block '{block_name}' failed check '{prop}': {err}"

                current_val = block.func(current_val)
                step_outputs.append(current_val)

            all_pipeline_results.append(step_outputs)

        return True, all_pipeline_results, None


def generate_edge_cases_numbers() -> List[int]:
    """Generates standard boundary test numbers for formal verification."""
    return [0, 1, -1, 42, -100, (1 << 31) - 1, -(1 << 31)]


def generate_edge_cases_strings() -> List[str]:
    """Generates boundary strings for property testing."""
    return ["", " ", "a", "hello world", "123", "!@#$%^&*()", "a" * 100]
