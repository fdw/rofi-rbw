from collections.abc import Sequence
from html import escape
from subprocess import run

from ..abstractionhelper import is_installed
from ..models.detailed_entry import DetailedEntry
from ..models.display_field_token import DisplayFieldToken
from ..models.entry import Entry
from ..models.keybinding import EntryKeybinding, MenuKeybinding, SyncKeybinding
from ..models.markers import DEFAULT, DISMISSED, SYNC, Dismissed, Sync
from ..models.selection import SelectedEntry, SelectedTargets
from .selector import Selector


class Rofi(Selector):
    @staticmethod
    def supported() -> bool:
        return is_installed("rofi")

    @staticmethod
    def name() -> str:
        return "rofi"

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
        parameters = [
            "rofi",
            "-markup-rows",
            "-dmenu",
            "-no-custom",
            "-format",
            "i",
            "-i",
            "-sort",
            "-p",
            prompt,
            *self.__build_parameters_for_keybindings(keybindings),
            *additional_args,
        ]

        if show_help_message and keybindings:
            parameters.extend(self.__format_keybindings_message(keybindings))

        rofi = run(
            parameters,
            input="\n".join(self.__format_rows(entries, display_fields, search_fields)),
            capture_output=True,
            encoding="utf-8",
        )

        if rofi.returncode == 1:
            return DISMISSED
        elif rofi.returncode >= 10:
            match keybindings[(rofi.returncode - 10)]:
                case SyncKeybinding():
                    return SYNC
                case EntryKeybinding(action=action, targets=targets):
                    return SelectedEntry(entries[int(rofi.stdout.strip())], action, targets)
        else:
            return SelectedEntry(entries[int(rofi.stdout.strip())], DEFAULT, (DEFAULT,))

    def __build_parameters_for_keybindings(
        self, keybindings: Sequence[SyncKeybinding | EntryKeybinding | MenuKeybinding]
    ) -> Sequence[str]:
        params = []
        for index, keybinding in enumerate(keybindings):
            params.extend([f"-kb-custom-{1 + index}", keybinding.shortcut])

        return params

    def __format_keybindings_message(self, keybindings: Sequence[SyncKeybinding | EntryKeybinding | MenuKeybinding]):
        return [
            "-mesg",
            " | ".join(
                [
                    f"<b>{keybinding.shortcut}</b>: {self._format_action_and_targets(keybinding)}"
                    for keybinding in keybindings
                ]
            ),
        ]

    def __format_rows(
        self,
        entries: Sequence[Entry],
        display_fields: Sequence[DisplayFieldToken],
        search_fields: Sequence[DisplayFieldToken],
    ) -> Sequence[str]:
        rows = []
        for entry, line in zip(entries, self._format_entries(entries, display_fields)):
            terms = self._search_terms(entry, search_fields)
            rows.append(f"{line}\0meta\x1f{terms}")
        return rows

    def _format_field(self, entry: Entry, token: DisplayFieldToken) -> str:
        match token:
            case DisplayFieldToken.NAME_ONLY:
                return f"<b>{escape(self._extract_field(entry, token))}</b>"
            case DisplayFieldToken.NAME_WITH_FOLDER:
                if entry.folder:
                    return (
                        f"{escape(self._extract_field(entry, DisplayFieldToken.FOLDER))}/"
                        f"<b>{escape(self._extract_field(entry, DisplayFieldToken.NAME_ONLY))}</b>"
                    )
                return f"<b>{escape(self._extract_field(entry, DisplayFieldToken.NAME_ONLY))}</b>"
            case _:
                return escape(self._extract_field(entry, token))

    def select_target(
        self,
        entry: DetailedEntry,
        show_help_message: bool,
        keybindings: Sequence[SyncKeybinding | MenuKeybinding],
        additional_args: Sequence[str],
    ) -> Dismissed | Sync | SelectedTargets:
        parameters = [
            "rofi",
            "-markup-rows",
            "-dmenu",
            "-no-custom",
            "-p",
            "Choose target",
            "-i",
            *self.__build_parameters_for_keybindings(keybindings),
            *additional_args,
        ]

        if show_help_message and keybindings:
            parameters.extend(self.__format_keybindings_message(keybindings))

        rofi = run(
            parameters,
            input="\n".join(self._format_targets_from_entry(entry)),
            capture_output=True,
            encoding="utf-8",
        )

        if rofi.returncode == 1:
            return DISMISSED
        elif rofi.returncode >= 10:
            match keybindings[(rofi.returncode - 10)]:
                case SyncKeybinding():
                    return SYNC
                case MenuKeybinding(action=action):
                    return SelectedTargets(self._extract_targets(rofi.stdout), action)
        else:
            return SelectedTargets(self._extract_targets(rofi.stdout), DEFAULT)
