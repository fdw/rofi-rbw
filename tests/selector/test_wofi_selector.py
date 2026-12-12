from rofi_rbw.models.markers import DEFAULT, DISMISSED
from rofi_rbw.models.selection import SelectedEntry, SelectedTargets
from rofi_rbw.models.targets import FieldTarget
from rofi_rbw.selector.wofi import Wofi

wofi = Wofi()


def test_show_selection_pick(mock_run, entries, tokens, default_entry):
    formatted_row = wofi._format_entries(entries, tokens)[0]
    mock_run("rofi_rbw.selector.wofi.run", 0, formatted_row)
    assert wofi.show_selection(entries, "p", False, tokens, [], (), []) == SelectedEntry(
        default_entry, DEFAULT, (DEFAULT,)
    )


def test_show_selection_crash_is_dismissed(mock_run, entries, tokens):
    mock_run("rofi_rbw.selector.wofi.run", 2, "")
    assert wofi.show_selection(entries, "p", False, tokens, [], (), []) is DISMISSED


def test_select_target_dismissed(mock_run, plain_credentials):
    mock_run("rofi_rbw.selector.wofi.run", 1, "")
    assert wofi.select_target(plain_credentials, False, (), []) is DISMISSED


def test_select_target_pick(mock_run, plain_credentials):
    mock_run("rofi_rbw.selector.wofi.run", 0, "Username: user\n")
    assert wofi.select_target(plain_credentials, False, (), []) == SelectedTargets([FieldTarget.USERNAME], DEFAULT)
