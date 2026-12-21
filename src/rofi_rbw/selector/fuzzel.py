from collections.abc import Sequence
from subprocess import run

from ..abstractionhelper import is_installed, is_wayland
from ..models.detailed_entry import DetailedEntry
from ..models.display_field_token import DisplayFieldToken
from ..models.entry import Entry
from ..models.keybinding import EntryKeybinding, MenuKeybinding, SyncKeybinding
from ..models.markers import DEFAULT, DISMISSED, SYNC, Dismissed, Sync
from ..models.selection import SelectedEntry, SelectedTargets
from .selector import Selector


class Fuzzel(Selector):
    @staticmethod
    def supported() -> bool:
        return is_wayland() and is_installed("fuzzel")

    @staticmethod
    def name() -> str:
        return "fuzzel"

    def show_selection(
        self,
        entries: Sequence[Entry],
        prompt: str,
        show_help_message: bool,
        display_fields: Sequence[DisplayFieldToken],
        keybindings: Sequence[SyncKeybinding | EntryKeybinding],
        additional_args: Sequence[str],
    ) -> Dismissed | Sync | SelectedEntry:
        parameters = [
            "fuzzel",
            "--dmenu",
            "--index",
            "-p",
            prompt,
            *self.__build_parameters_for_keybindings(keybindings),
            *additional_args,
        ]

        if show_help_message and keybindings:
            parameters.extend(self.__format_keybindings_message(keybindings))

        fuzzel = run(
            parameters,
            input="\n".join(self._format_entries(entries, display_fields)),
            capture_output=True,
            encoding="utf-8",
        )

        if fuzzel.returncode == 1:
            return DISMISSED
        elif fuzzel.returncode >= 10:
            match keybindings[(fuzzel.returncode - 10)]:
                case SyncKeybinding():
                    return SYNC
                case EntryKeybinding(action=action, targets=targets) if fuzzel.stdout.strip():
                    return SelectedEntry(entries[int(fuzzel.stdout.strip())], action, targets)
            return DISMISSED
        else:
            return SelectedEntry(entries[int(fuzzel.stdout.strip())], DEFAULT, (DEFAULT,))

    def __build_parameters_for_keybindings(
        self, keybindings: Sequence[SyncKeybinding | EntryKeybinding | MenuKeybinding]
    ) -> Sequence[str]:
        params = []
        for index, keybinding in enumerate(keybindings):
            params.append(
                f"--override=key-bindings.custom-{1 + index}={self.__translate_shortcut(keybinding.shortcut)}"
            )
        return params

    def __translate_shortcut(self, shortcut: str) -> str:
        return "+".join("Mod1" if token == "Alt" else token for token in shortcut.split("+"))

    def __format_keybindings_message(
        self, keybindings: Sequence[SyncKeybinding | EntryKeybinding | MenuKeybinding]
    ) -> Sequence[str]:
        return [
            "--mesg",
            " | ".join(
                f"{keybinding.shortcut}: {self._format_action_and_targets(keybinding)}" for keybinding in keybindings
            ),
        ]

    def select_target(
        self,
        entry: DetailedEntry,
        show_help_message: bool,
        keybindings: Sequence[SyncKeybinding | MenuKeybinding],
        additional_args: Sequence[str],
    ) -> Dismissed | Sync | SelectedTargets:
        parameters = [
            "fuzzel",
            "--dmenu",
            "-p",
            "Choose target",
            *self.__build_parameters_for_keybindings(keybindings),
            *additional_args,
        ]

        if show_help_message and keybindings:
            parameters.extend(self.__format_keybindings_message(keybindings))

        fuzzel = run(
            parameters,
            input="\n".join(self._format_targets_from_entry(entry)),
            capture_output=True,
            encoding="utf-8",
        )

        if fuzzel.returncode == 1:
            return DISMISSED
        elif fuzzel.returncode >= 10:
            match keybindings[(fuzzel.returncode - 10)]:
                case SyncKeybinding():
                    return SYNC
                case MenuKeybinding(action=action):
                    return SelectedTargets(self._extract_targets(fuzzel.stdout), action)
        else:
            return SelectedTargets(self._extract_targets(fuzzel.stdout), DEFAULT)
