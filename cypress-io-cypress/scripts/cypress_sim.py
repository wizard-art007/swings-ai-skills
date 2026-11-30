"""Cypress Testing Simulator & Flaky Test Pattern Detector.

Provides offline fluent assertions (cy.wrap, should), fixture management,
time-travel step recording, retry execution, and flaky test detection logic.
"""

from dataclasses import dataclass, field
import time
from typing import Any, Callable, Dict, List, Optional, Tuple


class CypressError(Exception):
    """Exception raised when a Cypress assertion or wait condition fails."""

    pass


@dataclass
class TimeTravelSnapshot:
    step_id: int
    command: str
    subject_repr: str
    passed: bool
    details: str
    timestamp: float = field(default_factory=time.time)


class CypressSubject:
    """Wraps a target object to provide fluent Cypress-style assertions."""

    def __init__(self, value: Any, context: "CypressContext"):
        self.value = value
        self.context = context

    def should(self, chainer: str, *args) -> "CypressSubject":
        passed = False
        details = ""
        try:
            passed, details = self._eval_assertion(chainer, *args)
        except Exception as e:
            passed = False
            details = str(e)

        snapshot = TimeTravelSnapshot(
            step_id=len(self.context.snapshots) + 1,
            command=f"should('{chainer}', {args})",
            subject_repr=repr(self.value),
            passed=passed,
            details=details,
        )
        self.context.snapshots.append(snapshot)

        if not passed:
            raise CypressError(f"Assertion failed: cy.should('{chainer}', {args}) - {details}")

        return self

    def _eval_assertion(self, chainer: str, *args) -> Tuple[bool, str]:
        c = chainer.lower()

        if c in ("eq", "equal", "to.equal"):
            expected = args[0]
            ok = self.value == expected
            return ok, f"expected {self.value!r} to equal {expected!r}"

        if c in ("not.eq", "not.equal"):
            expected = args[0]
            ok = self.value != expected
            return ok, f"expected {self.value!r} not to equal {expected!r}"

        if c in ("contain", "includes"):
            item = args[0]
            ok = item in self.value
            return ok, f"expected {self.value!r} to contain {item!r}"

        if c in ("have.property", "property"):
            prop_name = args[0]
            if isinstance(self.value, dict):
                has_prop = prop_name in self.value
                val = self.value.get(prop_name)
            else:
                has_prop = hasattr(self.value, prop_name)
                val = getattr(self.value, prop_name, None)

            if not has_prop:
                return False, f"target does not have property '{prop_name}'"

            if len(args) > 1:
                expected_val = args[1]
                ok = val == expected_val
                return ok, f"property '{prop_name}' value {val!r} matches expected {expected_val!r}"
            return True, f"property '{prop_name}' exists"

        if c in ("have.length", "length"):
            expected_len = args[0]
            actual_len = len(self.value)
            ok = actual_len == expected_len
            return ok, f"expected length {actual_len} to equal {expected_len}"

        if c in ("be.greaterthan", "gt"):
            val = args[0]
            ok = self.value > val
            return ok, f"expected {self.value!r} > {val!r}"

        if c in ("be.lessthan", "lt"):
            val = args[0]
            ok = self.value < val
            return ok, f"expected {self.value!r} < {val!r}"

        if c in ("be.true", "true"):
            ok = self.value is True
            return ok, f"expected {self.value!r} to be True"

        if c in ("be.false", "false"):
            ok = self.value is False
            return ok, f"expected {self.value!r} to be False"

        raise ValueError(f"Unsupported chainer: {chainer}")


class CypressContext:
    """Execution context providing cy API functions (wrap, fixture, get, wait_until)."""

    def __init__(
        self,
        fixtures: Optional[Dict[str, Any]] = None,
        state: Optional[Dict[str, Any]] = None,
    ):
        self.fixtures = fixtures or {}
        self.state = state or {}
        self.snapshots: List[TimeTravelSnapshot] = []

    def wrap(self, value: Any) -> CypressSubject:
        return CypressSubject(value, self)

    def fixture(self, name: str) -> CypressSubject:
        if name not in self.fixtures:
            raise KeyError(f"Fixture '{name}' not found")
        return self.wrap(self.fixtures[name])

    def get(self, key: str) -> CypressSubject:
        if key not in self.state:
            raise KeyError(f"State key '{key}' not found")
        return self.wrap(self.state[key])

    def set_state(self, key: str, value: Any):
        self.state[key] = value

    def wait_until(
        self,
        predicate: Callable[[], Any],
        timeout_ms: float = 1000.0,
        polling_ms: float = 20.0,
    ) -> CypressSubject:
        start = time.time()
        timeout_sec = timeout_ms / 1000.0
        polling_sec = polling_ms / 1000.0

        res = None
        while time.time() - start < timeout_sec:
            try:
                res = predicate()
                if res:
                    return self.wrap(res)
            except Exception:
                pass
            time.sleep(polling_sec)

        res = predicate()
        if not res:
            raise CypressError(f"wait_until timed out after {timeout_ms}ms")
        return self.wrap(res)


@dataclass
class SpecAttemptResult:
    attempt: int
    passed: bool
    error: Optional[str]
    snapshots: List[TimeTravelSnapshot]


@dataclass
class SpecRunSummary:
    spec_name: str
    passed: bool
    attempts: List[SpecAttemptResult]
    total_attempts: int


class FlakyTestPatternDetector:
    """Analyzes test execution history to identify flaky test patterns."""

    @staticmethod
    def analyze_spec_history(spec_name: str, runs: List[SpecRunSummary]) -> Dict[str, Any]:
        """Analyzes multiple test runs of a spec to determine flakiness.

        Pattern classifications:
        - STABLE_PASS: passed on 1st attempt in all runs
        - STABLE_FAIL: failed all attempts in all runs
        - RETRY_RECOVERED: passed after retries within one or more runs
        - INTERMITTENT: passed in some runs, failed in other runs
        """
        if not runs:
            return {
                "spec_name": spec_name,
                "is_flaky": False,
                "pattern": "UNKNOWN",
                "flakiness_score": 0.0,
                "recommendation": "No run data available.",
            }

        retry_recovered_count = 0
        run_passed_count = 0
        total_runs = len(runs)

        for r in runs:
            if r.passed:
                run_passed_count += 1
                if len(r.attempts) > 1:
                    retry_recovered_count += 1

        if run_passed_count == total_runs and retry_recovered_count == 0:
            pattern = "STABLE_PASS"
            is_flaky = False
            score = 0.0
            rec = "Test is stable."
        elif run_passed_count == 0:
            pattern = "STABLE_FAIL"
            is_flaky = False
            score = 0.0
            rec = "Test consistently fails. Fix underlying spec or code."
        elif retry_recovered_count > 0 and run_passed_count == total_runs:
            pattern = "RETRY_RECOVERED"
            is_flaky = True
            score = retry_recovered_count / total_runs
            rec = "Test passes on retry. Check async state timing, delays, or dynamic fixtures."
        else:
            pattern = "INTERMITTENT"
            is_flaky = True
            score = 1.0 - (abs(run_passed_count - (total_runs / 2.0)) / (total_runs / 2.0))
            rec = "Test outcome varies across runs. Investigate state isolation or race conditions."

        return {
            "spec_name": spec_name,
            "is_flaky": is_flaky,
            "pattern": pattern,
            "flakiness_score": round(score, 2),
            "total_runs": total_runs,
            "passed_runs": run_passed_count,
            "retry_recovered_runs": retry_recovered_count,
            "recommendation": rec,
        }


class CypressSpecRunner:
    """Executes specs with retries, fixture support, and flaky pattern analysis."""

    def __init__(self, fixtures: Optional[Dict[str, Any]] = None):
        self.fixtures = fixtures or {}
        self.history: Dict[str, List[SpecRunSummary]] = {}

    def register_fixture(self, name: str, data: Any):
        self.fixtures[name] = data

    def run_spec(
        self,
        spec_name: str,
        spec_func: Callable[[CypressContext], None],
        max_retries: int = 2,
        state: Optional[Dict[str, Any]] = None,
    ) -> SpecRunSummary:
        attempts = []
        spec_passed = False

        for attempt_idx in range(1, max_retries + 2):
            context = CypressContext(
                fixtures=self.fixtures.copy(),
                state=state.copy() if state else {},
            )
            err_msg = None
            passed = False
            try:
                spec_func(context)
                passed = True
                spec_passed = True
            except Exception as e:
                err_msg = str(e)
                passed = False

            attempts.append(
                SpecAttemptResult(
                    attempt=attempt_idx,
                    passed=passed,
                    error=err_msg,
                    snapshots=context.snapshots,
                )
            )

            if passed:
                break

        summary = SpecRunSummary(
            spec_name=spec_name,
            passed=spec_passed,
            attempts=attempts,
            total_attempts=len(attempts),
        )

        if spec_name not in self.history:
            self.history[spec_name] = []
        self.history[spec_name].append(summary)

        return summary

    def analyze_flaky_patterns(self) -> Dict[str, Dict[str, Any]]:
        results = {}
        for spec_name, runs in self.history.items():
            results[spec_name] = FlakyTestPatternDetector.analyze_spec_history(spec_name, runs)
        return results
