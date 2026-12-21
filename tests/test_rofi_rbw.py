from rofi_rbw.models.action import Action
from rofi_rbw.models.credentials import Credentials
from rofi_rbw.models.entry import Entry
from rofi_rbw.models.EntryType import EntryType
from rofi_rbw.models.markers import DEFAULT, DISMISSED, MENU, SYNC
from rofi_rbw.models.selection import SelectedEntry, SelectedTargets
from rofi_rbw.models.targets import FieldTarget

from .fakes import FakeCache, FakeRbw, FakeSelector, make_app

entry = Entry(name="github", folder="", username="user", type=EntryType.LOGIN, uris=[])
detailed = Credentials("test", "", [], "user", "pass", False, "", [])


def test_plain_enter_executes_cli_defaults():
    app = make_app(FakeSelector([SelectedEntry(entry, DEFAULT, (DEFAULT,))]), FakeRbw([entry], detailed))
    app.main()
    assert app.typer.typed == ["user", "pass"]


def test_keybinding_copy_password():
    app = make_app(
        FakeSelector([SelectedEntry(entry, Action.COPY, (FieldTarget.PASSWORD,))]), FakeRbw([entry], detailed)
    )
    app.main()
    assert app.clipboarder.copied == ["pass"]


def test_dismissed_stops():
    app = make_app(FakeSelector([DISMISSED]), FakeRbw([entry], detailed))
    app.main()
    assert app.typer.typed == []


def test_sync_relists_and_reshows():
    selector = FakeSelector([SYNC, SelectedEntry(entry, DEFAULT, (DEFAULT,))])
    app = make_app(selector, FakeRbw([entry], detailed))
    app.main()
    assert app.rbw.synced == 1
    assert selector.entry_calls == 2


def test_menu_resolves_pick_with_action_override():
    selector = FakeSelector(
        [
            SelectedEntry(entry, Action.COPY, (MENU,)),
            SelectedTargets([FieldTarget.PASSWORD], Action.TYPE),
        ]
    )
    app = make_app(selector, FakeRbw([entry], detailed))
    app.main()
    assert app.typer.typed == ["pass"]
    assert app.clipboarder.copied == []


def test_menu_dismissed_restarts_entry_selection():
    selector = FakeSelector(
        [SelectedEntry(entry, DEFAULT, (MENU,)), DISMISSED, SelectedEntry(entry, DEFAULT, (DEFAULT,))]
    )
    app = make_app(selector, FakeRbw([entry], detailed))
    app.main()
    assert selector.entry_calls == 2
    assert app.typer.typed == ["user", "pass"]


def test_multi_menu_splices_in_order():
    selector = FakeSelector(
        [
            SelectedEntry(entry, Action.TYPE, (MENU, MENU)),
            SelectedTargets([FieldTarget.USERNAME], DEFAULT),
            SelectedTargets([FieldTarget.PASSWORD], DEFAULT),
        ]
    )
    app = make_app(selector, FakeRbw([entry], detailed))
    app.main()
    assert app.typer.typed == ["user", "pass"]


def test_sync_relists_cache_sorted():
    selector = FakeSelector([SYNC, SelectedEntry(entry, DEFAULT, (DEFAULT,))])
    app = make_app(selector, FakeRbw([entry], detailed))
    app.cache = FakeCache()
    app.main()
    assert app.rbw.synced == 1
    assert app.cache.sort_calls == 2


def test_sync_in_menu_keeps_earlier_picks():
    selector = FakeSelector(
        [
            SelectedEntry(entry, Action.TYPE, (MENU, MENU)),
            SelectedTargets([FieldTarget.USERNAME], DEFAULT),
            SYNC,
            SelectedTargets([FieldTarget.PASSWORD], DEFAULT),
        ]
    )
    app = make_app(selector, FakeRbw([entry], detailed))
    app.main()
    assert app.rbw.synced == 1
    assert app.typer.typed == ["user", "pass"]


def test_sync_in_menu_refetches_entry():
    selector = FakeSelector(
        [
            SelectedEntry(entry, Action.TYPE, (MENU,)),
            SYNC,
            SelectedTargets([FieldTarget.PASSWORD], DEFAULT),
        ]
    )
    app = make_app(selector, FakeRbw([entry], detailed))
    app.main()
    assert app.rbw.synced == 1
    assert app.rbw.fetches == 2
    assert app.typer.typed == ["pass"]


def test_cli_target_menu_opens_menu():
    selector = FakeSelector(
        [SelectedEntry(entry, DEFAULT, (DEFAULT,)), SelectedTargets([FieldTarget.USERNAME], DEFAULT)]
    )
    app = make_app(selector, FakeRbw([entry], detailed), targets=(MENU,))
    app.main()
    assert app.typer.typed == ["user"]
