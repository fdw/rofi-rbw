from collections.abc import Sequence
from subprocess import run

from ..abstractionhelper import is_installed, is_wayland
from ..models.detailed_entry import DetailedEntry
from ..models.display_field_token import DisplayFieldToken
from ..models.entry import Entry
from ..models.keybinding import EntryKeybinding, MenuKeybinding, SyncKeybinding
from ..models.markers import DEFAULT, DISMISSED, Dismissed, Sync
from ..models.selection import SelectedEntry, SelectedTargets
from .selector import Selector


class Hyprlauncher(Selector):
    @staticmethod
    def supported() -> bool:
        return is_wayland() and is_installed("hyprlauncher")

    @staticmethod
    def name() -> str:
        return "hyprlauncher"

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
        parameters = ["hyprlauncher", "--dmenu", *additional_args]

        hyprlauncher = run(
            parameters,
            input="\n".join(self._format_entries(entries, display_fields)),
            capture_output=True,
            encoding="utf-8",
        )
        if hyprlauncher.returncode != 0 or not hyprlauncher.stdout.strip():
            return DISMISSED

        return SelectedEntry(self._find_entry(entries, hyprlauncher.stdout, display_fields), DEFAULT, (DEFAULT,))

    def select_target(
        self,
        entry: DetailedEntry,
        show_help_message: bool,
        keybindings: Sequence[SyncKeybinding | MenuKeybinding],
        additional_args: Sequence[str],
    ) -> Dismissed | Sync | SelectedTargets:
        parameters = ["hyprlauncher", "--dmenu", *additional_args]

        hyprlauncher = run(
            parameters,
            input="\n".join(self._format_targets_from_entry(entry)),
            capture_output=True,
            encoding="utf-8",
        )

        if hyprlauncher.returncode != 0 or not hyprlauncher.stdout.strip():
            return DISMISSED

        return SelectedTargets(self._extract_targets(hyprlauncher.stdout), DEFAULT)
