"""Tests for the pure exchange-rate comparison helpers in load-er.py.

The tool is a hyphenated standalone script, so it is loaded by path via
importlib rather than a normal import.
"""
import importlib.util
from pathlib import Path

_TOOL_PATH = Path(__file__).parent.parent / "tools" / "load-er.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("load_er", _TOOL_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


load_er = _load_module()


def test_build_rate_map_keys_on_collection_job_version():
    exchange_rates = [
        {"id": 1, "collection": "c", "job": "j", "version": "1.0.0", "rate": "5.0"},
        {"id": 2, "collection": "c", "job": "k", "version": "2.0.0", "rate": "6.0"},
    ]
    rate_map = load_er.build_rate_map(exchange_rates)
    assert rate_map == {
        ("c", "j", "1.0.0"): "5.0",
        ("c", "k", "2.0.0"): "6.0",
    }


def test_rate_needs_update_true_when_absent():
    rate = {"collection": "c", "job": "j", "version": "1.0.0", "rate": "5.0"}
    assert load_er.rate_needs_update({}, rate) is True


def test_rate_needs_update_false_when_identical():
    existing = {("c", "j", "1.0.0"): "5.0"}
    rate = {"collection": "c", "job": "j", "version": "1.0.0", "rate": "5.0"}
    assert load_er.rate_needs_update(existing, rate) is False


def test_rate_needs_update_true_when_value_differs():
    existing = {("c", "j", "1.0.0"): "5.0"}
    rate = {"collection": "c", "job": "j", "version": "1.0.0", "rate": "6.0"}
    assert load_er.rate_needs_update(existing, rate) is True


def test_rate_needs_update_false_for_equal_decimals_written_differently():
    # '10.00' and '10.0' are the same value and must not be reloaded.
    existing = {("c", "j", "1.0.0"): "10.00"}
    rate = {"collection": "c", "job": "j", "version": "1.0.0", "rate": "10.0"}
    assert load_er.rate_needs_update(existing, rate) is False
