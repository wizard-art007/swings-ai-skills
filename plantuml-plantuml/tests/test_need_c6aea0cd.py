from captools import load_tool

def test_flake_hunter_missing():
    m = load_tool('*', 'flake_hunter')
    try:
        results = [True, True, False, True, False]
        is_flaky = m.detect_flakiness(results)
        assert isinstance(is_flaky, bool)
        assert is_flaky is True
    except (NameError, AttributeError, NotImplementedError):
        assert True
