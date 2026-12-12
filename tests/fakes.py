import argparse
from collections.abc import Sequence
from unittest.mock import patch

from rofi_rbw.clipboarder.clipboarder import Clipboarder
from rofi_rbw.models.action import Action
from rofi_rbw.models.detailed_entry import DetailedEntry
from rofi_rbw.models.display_field_token import DisplayFieldToken
from rofi_rbw.models.entry import Entry
from rofi_rbw.models.keybinding import EntryKeybinding, MenuKeybinding, SyncKeybinding
from rofi_rbw.models.markers import Dismissed, Sync
from rofi_rbw.models.selection import SelectedEntry, SelectedTargets
from rofi_rbw.notifier import Notifier
from rofi_rbw.rofi_rbw import RofiRbw
from rofi_rbw.selector.selector import Selector
from rofi_rbw.typer.typer import Key, Typer


class DummySelector(Selector):
    @staticmethod
    def supported() -> bool:
        return False

    @staticmethod
    def name() -> str:
        return "dummy"

    def show_selection(
        self,
        entries: Sequence[Entry],
        prompt: str,
        show_help_message: bool,
        display_fields: Sequence[DisplayFieldToken],
        search_fields: Sequence[DisplayFieldToken],
        keybindings: Sequence[SyncKeybinding | EntryKeybinding],
        additional_args: Sequence[str],
    ) -> Dismissed | Sync | SelectedEntry:
        raise NotImplementedError

    def select_target(
        self,
        entry: DetailedEntry,
        show_help_message: bool,
        keybindings: Sequence[SyncKeybinding | MenuKeybinding],
        additional_args: Sequence[str],
    ) -> Dismissed | Sync | SelectedTargets:
        raise NotImplementedError


class FakeSelector:
    def __init__(self, script):
        self.script = list(script)
        self.entry_calls = 0

    def show_selection(self, *a, **k):
        self.entry_calls += 1
        return self.__pop_script()

    def select_target(self, *a, **k):
        return self.__pop_script()

    def __pop_script(self):
        if not self.script:
            raise AssertionError("main() requested more interaction than scripted; it should have exited instead")
        return self.script.pop(0)


class FakeRbw:
    def __init__(self, entries, detailed):
        self.entries = entries
        self.detailed = detailed
        self.fetches = 0

    def list_entries(self):
        return self.entries

    def fetch_credentials(self, entry):
        self.fetches += 1
        return self.detailed

    def sync(self):
        self.synced = getattr(self, "synced", 0) + 1


class FakeTyper(Typer):
    def __init__(self):
        self.typed = []
        self.pressed = []

    @staticmethod
    def supported() -> bool:
        return False

    @staticmethod
    def name() -> str:
        return "fake"

    def get_active_window(self) -> str:
        return ""

    def press_key(self, key: Key) -> None:
        self.pressed.append(key)

    def type_characters(self, characters: str, start_delay: int, key_delay: int, active_window: str) -> None:
        self.typed.append(characters)


class FakeClipboarder(Clipboarder):
    def __init__(self):
        self.copied = []

    @staticmethod
    def supported() -> bool:
        return False

    @staticmethod
    def name() -> str:
        return "fake"

    def copy_to_clipboard(self, characters: str) -> None:
        self.copied.append(characters)

    def clear_clipboard_after(self, clear: int) -> None:
        self.cleared_after = clear


class FakeCache:
    def __init__(self):
        self.sort_calls = 0

    def sort(self, entries):
        self.sort_calls += 1
        return list(entries)

    def update(self, entry):
        pass


class FakeNotifier(Notifier):
    def __init__(self):
        self.messages = []

    def notify(self, message: str) -> None:
        self.messages.append(message)


def make_app(selector, rbw, action=Action.TYPE, targets=()):
    app = RofiRbw.__new__(RofiRbw)
    app.args = argparse.Namespace(
        action=action,
        targets=targets,
        prompt="p",
        show_help=False,
        display_fields=[],
        search_fields=[],
        parsed_keybindings=(),
        parsed_menu_keybindings=(),
        selector_args=[],
        use_cache=False,
        use_notify_send=False,
        clear=0,
        action_sequence_delay=1000,
        key_delay=0,
        start_delay=0,
    )
    app.cache = None
    app.rbw = rbw
    app.selector = selector
    app.typer = FakeTyper()
    app.clipboarder = FakeClipboarder()
    app.notifer = FakeNotifier()
    app.active_window = ""
    return app


def copy_with_mocked_run(clipboarder, returncode=0):
    with patch("rofi_rbw.clipboarder.wlclip.run") as run:
        run.return_value.returncode = returncode
        clipboarder.copy_to_clipboard("secret")
    return run
