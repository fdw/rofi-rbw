import pytest

from rofi_rbw.models.card import Card
from rofi_rbw.models.credentials import Credentials
from rofi_rbw.models.identity import Identity
from rofi_rbw.models.note import Note
from rofi_rbw.models.targets import FieldTarget, TypeTarget


@pytest.mark.parametrize(
    ("entry", "expected_targets", "expected_values"),
    [
        (Note("test", "", [], "some notes"), [FieldTarget.NOTES], ["some notes"]),
        (
            Credentials("test", "", [], "user", "pass", False, "", []),
            [FieldTarget.USERNAME, FieldTarget.PASSWORD],
            ["user", "pass"],
        ),
        (
            Card("test", "", [], None, "1234", None, "1", "2025", "123", None),
            [FieldTarget.NUMBER, FieldTarget.EXPIRY, FieldTarget.CODE],
            ["1234", "2025-01", "123"],
        ),
        (
            Identity("test", "", [], first_name="Taro", last_name="Yamada"),
            [FieldTarget.FIRST_NAME, FieldTarget.LAST_NAME],
            ["Taro", "Yamada"],
        ),
    ],
    ids=["note", "credentials", "card", "identity"],
)
def test_default_target_return_values(entry, expected_targets, expected_values):
    assert entry.default_target == expected_targets
    for target, expected in zip(entry.default_target, expected_values, strict=True):
        assert entry[target] == expected


def test_autotype_sequence_classifies_targets():
    from rofi_rbw.models.field import Field

    entry = Credentials("test", "", [Field("_autotype", "username:tab:password", None)], "user", "pass")
    sequence = entry.autotype_sequence
    assert sequence == [FieldTarget.USERNAME, TypeTarget.TAB, FieldTarget.PASSWORD]
    assert isinstance(sequence[0], FieldTarget)
    assert isinstance(sequence[1], TypeTarget)
