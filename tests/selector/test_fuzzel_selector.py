from rofi_rbw.models.action import Action
from rofi_rbw.models.keybinding import EntryKeybinding, MenuKeybinding, SyncKeybinding
from rofi_rbw.models.markers import DEFAULT, DISMISSED, MENU, SYNC
from rofi_rbw.models.selection import SelectedEntry, SelectedTargets
from rofi_rbw.models.targets import FieldTarget
from rofi_rbw.selector.fuzzel import Fuzzel

fuzzel = Fuzzel()


def test_show_selection_dismissed(mock_run, entries, tokens):
    mock_run("rofi_rbw.selector.fuzzel.run", 1, "")
    assert fuzzel.show_selection(entries, "p", False, tokens, [], (), []) is DISMISSED


def test_show_selection_plain_pick(mock_run, entries, tokens, second_entry):
    mock_run("rofi_rbw.selector.fuzzel.run", 0, "1")
    result = fuzzel.show_selection(entries, "p", False, tokens, [], (), [])
    assert result == SelectedEntry(second_entry, DEFAULT, (DEFAULT,))


def test_show_selection_keybinding(mock_run, entries, tokens, default_entry):
    keybindings = [EntryKeybinding("Alt+m", DEFAULT, (MENU,)), SyncKeybinding("Alt+s")]
    mock_run("rofi_rbw.selector.fuzzel.run", 10, "0")
    result = fuzzel.show_selection(entries, "p", False, tokens, [], keybindings, [])
    assert result == SelectedEntry(default_entry, DEFAULT, (MENU,))
    mock_run("rofi_rbw.selector.fuzzel.run", 11, "0")
    assert fuzzel.show_selection(entries, "p", False, tokens, [], keybindings, []) is SYNC


def test_keybinding_with_empty_stdout_is_dismissed(mock_run, entries, tokens):
    keybindings = [EntryKeybinding("Alt+m", DEFAULT, (MENU,))]
    mock_run("rofi_rbw.selector.fuzzel.run", 10, "")
    assert fuzzel.show_selection(entries, "p", False, tokens, [], keybindings, []) is DISMISSED


def test_select_target_pick(mock_run, plain_credentials):
    mock_run("rofi_rbw.selector.fuzzel.run", 0, "Username: user\n")
    assert fuzzel.select_target(plain_credentials, False, (), []) == SelectedTargets([FieldTarget.USERNAME], DEFAULT)


def test_select_target_sync_keybinding(mock_run, plain_credentials):
    keybindings = [SyncKeybinding("Alt+s")]
    mock_run("rofi_rbw.selector.fuzzel.run", 10, "Username: user\n")
    assert fuzzel.select_target(plain_credentials, False, keybindings, []) is SYNC


def test_select_target_menu_keybinding(mock_run, plain_credentials):
    keybindings = [MenuKeybinding("Alt+t", Action.TYPE)]
    mock_run("rofi_rbw.selector.fuzzel.run", 10, "Username: user\n")
    assert fuzzel.select_target(plain_credentials, False, keybindings, []) == SelectedTargets(
        [FieldTarget.USERNAME], Action.TYPE
    )
