import pytest

from rofi_rbw.argument_parsing import parse_arguments
from rofi_rbw.models.action import Action
from rofi_rbw.models.keybinding import EntryKeybinding, MenuKeybinding, SyncKeybinding
from rofi_rbw.models.markers import DEFAULT, MENU


def test_default_keybindings_do_not_warn(capsys):
    args = parse_arguments([])
    assert "deprecated" not in capsys.readouterr().err.lower()
    menu_binding = next(k for k in args.parsed_keybindings if k.shortcut == "Alt+m")
    assert menu_binding == EntryKeybinding("Alt+m", DEFAULT, (MENU,))


def test_legacy_empty_action_translates_with_warning(capsys):
    args = parse_arguments(["--keybindings", "Alt+m::menu"])
    err = capsys.readouterr().err
    assert "Alt+m::menu" in err and "Alt+m:default:menu" in err and "deprecated" in err.lower()
    assert args.parsed_keybindings[0] == EntryKeybinding("Alt+m", DEFAULT, (MENU,))


def test_legacy_action_without_targets_translates(capsys):
    args = parse_arguments(["--keybindings", "Alt+x:copy"])
    assert args.parsed_keybindings[0] == EntryKeybinding("Alt+x", Action.COPY, (DEFAULT,))
    assert "Alt+x:copy:default" in capsys.readouterr().err


def test_cancel_keybinding_errors(capsys):
    with pytest.raises(SystemExit):
        parse_arguments(["--keybindings", "Ctrl+x:cancel"])
    assert 'unknown action "cancel"' in capsys.readouterr().err


def test_sync_keybinding_and_errors():
    assert parse_arguments(["--keybindings", "Alt+s:sync"]).parsed_keybindings[0] == SyncKeybinding("Alt+s")
    with pytest.raises(SystemExit):
        parse_arguments(["--keybindings", "Alt+s:sync:password"])


def test_menu_keybindings_parse():
    args = parse_arguments(["--menu-keybindings", "Alt+t:type,Alt+d:default,Alt+s:sync"])
    assert args.parsed_menu_keybindings == [
        MenuKeybinding("Alt+t", Action.TYPE),
        MenuKeybinding("Alt+d", DEFAULT),
        SyncKeybinding("Alt+s"),
    ]


def test_repeated_menu_and_default_targets_allowed():
    args = parse_arguments(["--keybindings", "Alt+x:copy:menu:menu"])
    assert args.parsed_keybindings[0].targets == (MENU, MENU)
    args = parse_arguments(["--keybindings", "Alt+x:copy:default:default"])
    assert args.parsed_keybindings[0].targets == (DEFAULT, DEFAULT)


def test_action_choices_shrunk():
    for gone in ("sync", "cancel", "default"):
        with pytest.raises(SystemExit):
            parse_arguments(["--action", gone])


def test_cli_target_rejections():
    with pytest.raises(SystemExit):
        parse_arguments(["--target", "default"])
    assert parse_arguments(["--target", "menu"]).targets == (MENU,)
