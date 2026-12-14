"""
PHPUnit Simulator in Python.
Simulates PHPUnit xUnit testing architecture, assertions, test runner, suite execution,
data providers, test doubles (mocks), and reporting.
"""

from typing import Any, Callable, Dict, List, Optional, Tuple, Type, Union
import time
import json


class PHPUnitAssertionError(AssertionError):
    """Exception raised when a PHPUnit assertion fails."""
    pass


class TestCase:
    """Base class for PHPUnit-style test cases."""
    __test__ = False

    def __init__(self, method_name: str = "run_test"):
        self.method_name = method_name
        self._assertion_count = 0

    @property
    def assertion_count(self) -> int:
        return self._assertion_count

    def reset_assertion_count(self) -> None:
        self._assertion_count = 0

    def _increment_assertion(self) -> None:
        self._assertion_count += 1

    @classmethod
    def set_up_before_class(cls) -> None:
        """Hook called before any tests in the class run."""
        pass

    @classmethod
    def tear_down_after_class(cls) -> None:
        """Hook called after all tests in the class run."""
        pass

    def set_up(self) -> None:
        """Hook called before each test method."""
        pass

    def tear_down(self) -> None:
        """Hook called after each test method."""
        pass

    def assert_equals(self, expected: Any, actual: Any, message: str = "") -> None:
        self._increment_assertion()
        if expected != actual:
            msg = message or f"Failed asserting that {actual!r} matches expected {expected!r}."
            raise PHPUnitAssertionError(msg)

    def assert_same(self, expected: Any, actual: Any, message: str = "") -> None:
        self._increment_assertion()
        if type(expected) is not type(actual) or expected != actual:
            msg = message or f"Failed asserting that {actual!r} ({type(actual).__name__}) is identical to {expected!r} ({type(expected).__name__})."
            raise PHPUnitAssertionError(msg)

    def assert_not_equals(self, expected: Any, actual: Any, message: str = "") -> None:
        self._increment_assertion()
        if expected == actual:
            msg = message or f"Failed asserting that {actual!r} is not equal to {expected!r}."
            raise PHPUnitAssertionError(msg)

    def assert_true(self, condition: Any, message: str = "") -> None:
        self._increment_assertion()
        if condition is not True:
            msg = message or f"Failed asserting that {condition!r} is true."
            raise PHPUnitAssertionError(msg)

    def assert_false(self, condition: Any, message: str = "") -> None:
        self._increment_assertion()
        if condition is not False:
            msg = message or f"Failed asserting that {condition!r} is false."
            raise PHPUnitAssertionError(msg)

    def assert_null(self, actual: Any, message: str = "") -> None:
        self._increment_assertion()
        if actual is not None:
            msg = message or f"Failed asserting that {actual!r} is null."
            raise PHPUnitAssertionError(msg)

    def assert_not_null(self, actual: Any, message: str = "") -> None:
        self._increment_assertion()
        if actual is None:
            msg = message or "Failed asserting that value is not null."
            raise PHPUnitAssertionError(msg)

    def assert_count(self, expected_count: int, haystack: Any, message: str = "") -> None:
        self._increment_assertion()
        try:
            actual_count = len(haystack)
        except TypeError:
            raise PHPUnitAssertionError(f"Argument of type {type(haystack).__name__} is not countable.")
        if actual_count != expected_count:
            msg = message or f"Failed asserting that actual size {actual_count} matches expected size {expected_count}."
            raise PHPUnitAssertionError(msg)

    def assert_contains(self, needle: Any, haystack: Any, message: str = "") -> None:
        self._increment_assertion()
        try:
            contains = needle in haystack
        except TypeError:
            contains = False
        if not contains:
            msg = message or f"Failed asserting that {haystack!r} contains {needle!r}."
            raise PHPUnitAssertionError(msg)

    def assert_string_contains_string(self, needle: str, haystack: str, message: str = "") -> None:
        self._increment_assertion()
        if not isinstance(needle, str) or not isinstance(haystack, str):
            raise PHPUnitAssertionError("Arguments to assert_string_contains_string must be strings.")
        if needle not in haystack:
            msg = message or f"Failed asserting that string '{haystack}' contains '{needle}'."
            raise PHPUnitAssertionError(msg)

    def assert_array_has_key(self, key: Any, array_or_dict: Any, message: str = "") -> None:
        self._increment_assertion()
        if not isinstance(array_or_dict, (dict, list, tuple, set)):
            raise PHPUnitAssertionError(f"Target is not an array or dict, got {type(array_or_dict).__name__}.")
        if key not in array_or_dict:
            msg = message or f"Failed asserting that array/dict has key or index {key!r}."
            raise PHPUnitAssertionError(msg)

    def assert_instance_of(self, expected_type: Union[type, Tuple[type, ...]], actual: Any, message: str = "") -> None:
        self._increment_assertion()
        if not isinstance(actual, expected_type):
            msg = message or f"Failed asserting that {actual!r} is an instance of {expected_type}."
            raise PHPUnitAssertionError(msg)

    def assert_empty(self, actual: Any, message: str = "") -> None:
        self._increment_assertion()
        if bool(actual):
            msg = message or f"Failed asserting that {actual!r} is empty."
            raise PHPUnitAssertionError(msg)

    def assert_not_empty(self, actual: Any, message: str = "") -> None:
        self._increment_assertion()
        if not bool(actual):
            msg = message or "Failed asserting that value is not empty."
            raise PHPUnitAssertionError(msg)


class TestResult:
    """Stores test execution outcomes and statistics."""
    __test__ = False

    def __init__(self):
        self.total_runs = 0
        self.assertions = 0
        self.passed = 0
        self.failed = []
        self.errors = []
        self.skipped = []
        self.duration = 0.0

    def add_pass(self, test_name: str, assertion_count: int):
        self.total_runs += 1
        self.assertions += assertion_count
        self.passed += 1

    def add_failure(self, test_name: str, assertion_count: int, error_message: str):
        self.total_runs += 1
        self.assertions += assertion_count
        self.failed.append({"test": test_name, "message": error_message})

    def add_error(self, test_name: str, assertion_count: int, error_message: str):
        self.total_runs += 1
        self.assertions += assertion_count
        self.errors.append({"test": test_name, "message": error_message})

    def add_skip(self, test_name: str, reason: str):
        self.skipped.append({"test": test_name, "reason": reason})

    def is_successful(self) -> bool:
        return len(self.failed) == 0 and len(self.errors) == 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_runs": self.total_runs,
            "assertions": self.assertions,
            "passed": self.passed,
            "failures": len(self.failed),
            "errors": len(self.errors),
            "skipped": len(self.skipped),
            "duration": round(self.duration, 4),
            "failed_details": self.failed,
            "error_details": self.errors,
            "skipped_details": self.skipped,
        }


class TestSuite:
    """A collection of test cases."""
    __test__ = False

    def __init__(self, name: str = "DefaultTestSuite"):
        self.name = name
        self.test_classes: List[Type[TestCase]] = []

    def add_test_case(self, test_class: Type[TestCase]) -> None:
        self.test_classes.append(test_class)


class MockDouble:
    """A lightweight mock object for PHPUnit-style test doubles."""
    def __init__(self, name: str = "MockDouble"):
        self._name = name
        self._method_returns: Dict[str, Any] = {}
        self._method_calls: Dict[str, List[Tuple[Any, ...]]] = {}

    def expects_method(self, method_name: str, return_value: Any = None) -> "MockDouble":
        self._method_returns[method_name] = return_value
        if method_name not in self._method_calls:
            self._method_calls[method_name] = []
        return self

    def __getattr__(self, name: str):
        if name.startswith("_"):
            raise AttributeError(name)
        def mock_method(*args, **kwargs):
            if name not in self._method_calls:
                self._method_calls[name] = []
            self._method_calls[name].append(args)
            return self._method_returns.get(name, None)
        return mock_method

    def get_call_count(self, method_name: str) -> int:
        return len(self._method_calls.get(method_name, []))


class TestRunner:
    """Executes TestCase classes and TestSuites, gathering TestResult."""
    __test__ = False

    def run(self, suite_or_classes: Union[TestSuite, List[Type[TestCase]], Type[TestCase]]) -> TestResult:
        result = TestResult()
        start_time = time.time()

        if isinstance(suite_or_classes, TestSuite):
            classes = suite_or_classes.test_classes
        elif isinstance(suite_or_classes, type) and issubclass(suite_or_classes, TestCase):
            classes = [suite_or_classes]
        elif isinstance(suite_or_classes, list):
            classes = suite_or_classes
        else:
            classes = []

        for cls in classes:
            cls.set_up_before_class()

            methods = [
                m for m in dir(cls)
                if callable(getattr(cls, m)) and m.startswith("test") and not m.startswith("__")
            ]

            for m_name in sorted(methods):
                instance = cls(m_name)
                full_name = f"{cls.__name__}::{m_name}"

                method_obj = getattr(instance, m_name)
                if getattr(method_obj, "__skipped__", False):
                    reason = getattr(method_obj, "__skip_reason__", "Skipped")
                    result.add_skip(full_name, reason)
                    continue

                try:
                    instance.set_up()
                    method_obj()
                    instance.tear_down()
                    result.add_pass(full_name, instance.assertion_count)
                except PHPUnitAssertionError as e:
                    try:
                        instance.tear_down()
                    except Exception:
                        pass
                    result.add_failure(full_name, instance.assertion_count, str(e))
                except Exception as e:
                    try:
                        instance.tear_down()
                    except Exception:
                        pass
                    result.add_error(full_name, instance.assertion_count, f"{type(e).__name__}: {str(e)}")

            cls.tear_down_after_class()

        result.duration = time.time() - start_time
        return result


def mark_skipped(reason: str = "Test skipped"):
    """Decorator to mark a test method as skipped."""
    def decorator(func):
        func.__skipped__ = True
        func.__skip_reason__ = reason
        return func
    return decorator


def data_provider(data_func: Callable):
    """Decorator to run a test with multiple datasets provided by data_func."""
    def decorator(test_func):
        def wrapper(self, *args, **kwargs):
            dataset = data_func()
            for data_item in dataset:
                if isinstance(data_item, (tuple, list)):
                    test_func(self, *data_item)
                else:
                    test_func(self, data_item)
        return wrapper
    return decorator
