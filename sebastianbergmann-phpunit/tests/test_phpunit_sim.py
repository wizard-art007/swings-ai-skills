import sys
import pytest

sys.path.insert(0, 'scripts')

from phpunit_sim import (
    TestCase,
    TestSuite,
    TestRunner,
    TestResult,
    MockDouble,
    PHPUnitAssertionError,
    mark_skipped,
    data_provider,
)


def test_phpunit_assertions_pass_and_fail():
    tc = TestCase()

    # Passing assertions
    tc.assert_equals(42, 42)
    tc.assert_same(True, True)
    tc.assert_true(True)
    tc.assert_false(False)
    tc.assert_null(None)
    tc.assert_not_null("hello")
    tc.assert_count(3, [1, 2, 3])
    tc.assert_contains(2, [1, 2, 3])
    tc.assert_string_contains_string("unit", "phpunit")
    tc.assert_array_has_key("key", {"key": "val"})
    tc.assert_instance_of(int, 42)
    tc.assert_empty([])
    tc.assert_not_empty([1])

    assert tc.assertion_count == 13

    # Reset assertion count before failure testing
    tc.reset_assertion_count()
    assert tc.assertion_count == 0

    # Failing assertions
    with pytest.raises(PHPUnitAssertionError):
        tc.assert_equals(42, 100)
    with pytest.raises(PHPUnitAssertionError):
        tc.assert_same(42, "42")
    with pytest.raises(PHPUnitAssertionError):
        tc.assert_true(False)
    with pytest.raises(PHPUnitAssertionError):
        tc.assert_false(True)
    with pytest.raises(PHPUnitAssertionError):
        tc.assert_null("not null")
    with pytest.raises(PHPUnitAssertionError):
        tc.assert_not_null(None)
    with pytest.raises(PHPUnitAssertionError):
        tc.assert_count(5, [1, 2, 3])
    with pytest.raises(PHPUnitAssertionError):
        tc.assert_contains(99, [1, 2, 3])
    with pytest.raises(PHPUnitAssertionError):
        tc.assert_string_contains_string("foo", "bar")
    with pytest.raises(PHPUnitAssertionError):
        tc.assert_array_has_key("missing", {"key": "val"})
    with pytest.raises(PHPUnitAssertionError):
        tc.assert_instance_of(str, 123)
    with pytest.raises(PHPUnitAssertionError):
        tc.assert_empty([1, 2])
    with pytest.raises(PHPUnitAssertionError):
        tc.assert_not_empty([])

    assert tc.assertion_count == 13


def test_phpunit_test_runner_and_suite():
    class SampleCalcTest(TestCase):
        __test__ = False

        def set_up(self):
            self.value = 10

        def test_add(self):
            self.value += 5
            self.assert_equals(15, self.value)

        def test_sub_fail(self):
            self.value -= 3
            self.assert_equals(999, self.value)

        @mark_skipped("Skipping feature")
        def test_skip(self):
            pass

    runner = TestRunner()
    result = runner.run(SampleCalcTest)

    assert result.total_runs == 2
    assert result.passed == 1
    assert len(result.failed) == 1
    assert len(result.skipped) == 1
    assert not result.is_successful()

    dict_report = result.to_dict()
    assert dict_report["passed"] == 1
    assert dict_report["failures"] == 1
    assert dict_report["skipped"] == 1


def test_phpunit_data_provider():
    def numbers():
        return [(1, 1, 2), (2, 3, 5), (10, 20, 30)]

    class DataTest(TestCase):
        __test__ = False

        @data_provider(numbers)
        def test_sum(self, a, b, expected):
            self.assert_equals(expected, a + b)

    runner = TestRunner()
    result = runner.run(DataTest)

    assert result.passed == 1
    assert result.assertions == 3
    assert result.is_successful()


def test_phpunit_mock_double():
    mock = MockDouble("UserService")
    mock.expects_method("get_role", "admin")

    role = mock.get_role(42)
    assert role == "admin"
    assert mock.get_call_count("get_role") == 1


def test_phpunit_suite_execution():
    class TestA(TestCase):
        __test__ = False

        def test_one(self):
            self.assert_true(True)

    class TestB(TestCase):
        __test__ = False

        def test_two(self):
            self.assert_equals("a", "a")

    suite = TestSuite("CombinedSuite")
    suite.add_test_case(TestA)
    suite.add_test_case(TestB)

    runner = TestRunner()
    result = runner.run(suite)

    assert result.total_runs == 2
    assert result.passed == 2
    assert result.is_successful()
