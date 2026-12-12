import pytest

from rofi_rbw.models.action import Action
from rofi_rbw.models.display_field_token import DisplayFieldToken
from rofi_rbw.models.keybinding import EntryKeybinding, MenuKeybinding, SyncKeybinding
from rofi_rbw.models.markers import DEFAULT, DISMISSED, MENU, SYNC
from rofi_rbw.models.selection import SelectedEntry, SelectedTargets
from rofi_rbw.models.targets import FieldTarget
from rofi_rbw.selector.rofi import Rofi

rofi = Rofi()


def test_show_selection_dismissed(mock_run, entries, tokens):
    mock_run("rofi_rbw.selector.rofi.run", 1, "")
    assert rofi.show_selection(entries, "p", False, tokens, [], (), []) is DISMISSED


def test_show_selection_plain_pick(mock_run, entries, tokens, second_entry):
    mock_run("rofi_rbw.selector.rofi.run", 0, "1")
    result = rofi.show_selection(entries, "p", False, tokens, [], (), [])
    assert result == SelectedEntry(second_entry, DEFAULT, (DEFAULT,))


def test_show_selection_keybinding(mock_run, entries, tokens, default_entry):
    keybindings = [EntryKeybinding("Alt+m", DEFAULT, (MENU,)), SyncKeybinding("Alt+s")]
    mock_run("rofi_rbw.selector.rofi.run", 10, "0")
    result = rofi.show_selection(entries, "p", False, tokens, [], keybindings, [])
    assert result == SelectedEntry(default_entry, DEFAULT, (MENU,))
    mock_run("rofi_rbw.selector.rofi.run", 11, "0")
    assert rofi.show_selection(entries, "p", False, tokens, [], keybindings, []) is SYNC


def test_select_target_pick(mock_run, plain_credentials):
    mock_run("rofi_rbw.selector.rofi.run", 0, "Username: user\n")
    assert rofi.select_target(plain_credentials, False, (), []) == SelectedTargets([FieldTarget.USERNAME], DEFAULT)


def test_select_target_sync_keybinding(mock_run, plain_credentials):
    keybindings = [SyncKeybinding("Alt+s")]
    mock_run("rofi_rbw.selector.rofi.run", 10, "Username: user\n")
    assert rofi.select_target(plain_credentials, False, keybindings, []) is SYNC


def test_select_target_menu_keybinding(mock_run, plain_credentials):
    keybindings = [MenuKeybinding("Alt+t", Action.TYPE)]
    mock_run("rofi_rbw.selector.rofi.run", 10, "Username: user\n")
    assert rofi.select_target(plain_credentials, False, keybindings, []) == SelectedTargets(
        [FieldTarget.USERNAME], Action.TYPE
    )


@pytest.mark.parametrize(
    ("token", "expected"),
    [
        (DisplayFieldToken.NAME_ONLY, "<b>github</b>"),
        (DisplayFieldToken.NAME_WITH_FOLDER, "personal/<b>github</b>"),
        (DisplayFieldToken.FOLDER, "personal"),
        (DisplayFieldToken.USER, "user"),
        (DisplayFieldToken.FIRST_URI, "https://github.com"),
    ],
    ids=["name_only", "name_with_folder", "folder", "user", "first_uri"],
)
def test_rofi_format_field(default_entry, token, expected):
    assert rofi._format_field(default_entry, token) == expected


@pytest.mark.parametrize(
    ("tokens", "expected"),
    [
        (
            [DisplayFieldToken.NAME_WITH_FOLDER, DisplayFieldToken.USER],
            ["personal/<b>github</b>  user      ", "<b>site</b>             longeruser"],
        ),
        (
            [DisplayFieldToken.NAME_ONLY, DisplayFieldToken.USER],
            ["<b>github</b>  user      ", "<b>site</b>    longeruser"],
        ),
        (
            [DisplayFieldToken.FOLDER, DisplayFieldToken.FIRST_URI],
            ["personal  https://github.com ", "          https://example.com"],
        ),
    ],
    ids=["name_with_folder_user", "name_only_user", "folder_uri"],
)
def test_rofi_format_entries(default_entry, second_entry, tokens, expected):
    assert rofi._format_entries([default_entry, second_entry], tokens) == expected


@pytest.mark.parametrize(
    ("tokens", "index"),
    [
        ([DisplayFieldToken.NAME_WITH_FOLDER, DisplayFieldToken.USER], 0),
        ([DisplayFieldToken.NAME_ONLY, DisplayFieldToken.USER], 1),
    ],
    ids=["name_with_folder_user", "name_only_user"],
)
def test_rofi_find_entry(default_entry, second_entry, tokens, index):
    formatted = rofi._format_entries([default_entry, second_entry], tokens)[index]
    found = rofi._find_entry([default_entry, second_entry], formatted, tokens)
    assert found == [default_entry, second_entry][index]


def test_rofi_search_terms_name_token_uses_plain_name(default_entry):
    assert rofi._search_terms(default_entry, [DisplayFieldToken.NAME_ONLY]) == "github"
