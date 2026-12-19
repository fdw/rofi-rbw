import pytest

from rofi_rbw.models.targets import FieldTarget, TypeTarget, parseTarget


def test_of_classifies_control_tokens_as_enum_members():
    assert parseTarget("delay") is TypeTarget.DELAY


def test_of_classifies_everything_else_as_field_target():
    target = parseTarget("username")
    assert isinstance(target, FieldTarget)
    assert target == FieldTarget("username")


def test_of_strips_whitespace_before_token_match():
    assert parseTarget(" tab ") is TypeTarget.TAB


def test_field_target_value_equality():
    assert FieldTarget("username") == FieldTarget.USERNAME
    assert FieldTarget("Password") == FieldTarget.PASSWORD
    assert FieldTarget("tab") != TypeTarget.TAB
    assert FieldTarget("custom") != FieldTarget("other")


def test_constants_are_classified():
    assert isinstance(FieldTarget.USERNAME, FieldTarget)
    assert FieldTarget.USERNAME.raw == "username"
    assert isinstance(FieldTarget.MENU, FieldTarget)
    assert isinstance(TypeTarget.TAB, TypeTarget)


def test_normalization_is_preserved():
    assert FieldTarget("URI 2").raw == "uri 2"
    assert FieldTarget(" uri 2 ").raw == "uri 2"
    assert FieldTarget("CustomField").raw == "CustomField"


def test_uri_index():
    assert FieldTarget("uri").uri_index() == 0
    assert FieldTarget("uri 3").uri_index() == 2
    with pytest.raises(IndexError):
        FieldTarget("username").uri_index()
