"""Regression tests for copying variable metadata."""

from collections import OrderedDict

import metacsv
import pytest

from metacsv.core.internals import Variables


def test_variables_copy_nested_metadata():
    variables = Variables(OrderedDict([
        ("temperature", {"unit": "K", "description": "Original",
                         "quality": {"flags": ["checked"]}}),
        ("pressure", {"unit": "Pa"}),
    ]))

    cloned = variables.copy()
    assert cloned == variables
    assert list(cloned) == ["temperature", "pressure"]
    cloned["temperature"]["unit"] = "C"
    cloned["temperature"]["quality"]["flags"].append("edited")
    variables["pressure"]["unit"] = "hPa"

    assert variables["temperature"]["unit"] == "K"
    assert variables["temperature"]["quality"]["flags"] == ["checked"]
    assert cloned["pressure"]["unit"] == "Pa"


@pytest.mark.parametrize("constructor", [metacsv.Series, metacsv.DataFrame])
def test_container_copy_variables(constructor):
    original = constructor([1, 2], variables={"value": {"unit": "m"}})
    cloned = original.copy()
    cloned.variables["value"]["unit"] = "cm"
    assert original.variables["value"]["unit"] == "m"
    assert cloned.variables["value"]["unit"] == "cm"


@pytest.mark.parametrize("data", [None, {}])
def test_empty_variables_copy(data):
    original = Variables(data)
    cloned = original.copy()
    assert len(cloned) == 0
    cloned["new"] = {"unit": "s"}
    assert "new" not in original


def test_variables_wrapper_constructor_preserves_keys():
    metadata = Variables({"value": {"unit": "m"}})
    original = metacsv.DataFrame([1, 2], variables=metadata,
                                 attrs={"variables": {"other": {"unit": "s"}}})
    assert set(original.variables) == {"other", "value"}
    assert original.variables["value"]["unit"] == "m"
    original.variables["value"]["unit"] = "cm"
    assert metadata["value"]["unit"] == "m"
    empty = metacsv.DataFrame([1], variables=Variables())
    assert len(empty.variables) == 0
