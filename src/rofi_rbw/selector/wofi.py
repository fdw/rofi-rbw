from collections.abc import Sequence
from subprocess import run
from typing import Never

from ..abstractionhelper import is_installed, is_wayland
from ..models.action import Action
from ..models.detailed_entry import DetailedEntry
from ..models.display_field_token import DisplayFieldToken
from ..models.entry import Entry
from ..models.keybinding import Keybinding
from ..models.targets import FieldTarget
from .selector import Selector


class Wofi(Selector):
    @staticmethod
    def supported() -> bool:
        return is_wayland() and is_installed("wofi")

    @staticmethod
    def name() -> str:
        return "wofi"

    def show_selection(
        self,
        entries: Sequence[Entry],
        prompt: str,
        show_help_message: bool,
        display_fields: Sequence[DisplayFieldToken],
        keybindings: Sequence[Keybinding],
        additional_args: Sequence[str],
    ) -> tuple[Sequence[Never], Action | None, Entry | None]:
        parameters = ["wofi", "--dmenu", "-p", prompt, *additional_args]

        wofi = run(
            parameters,
            input="\n".join(self._format_entries(entries, display_fields)),
            capture_output=True,
            encoding="utf-8",
        )
        if wofi.returncode == 0:
            return (), None, self._find_entry(entries, wofi.stdout, display_fields)
        else:
            return (), Action.CANCEL, None

    def select_target(
        self,
        entry: DetailedEntry,
        show_help_message: bool,
        keybindings: Sequence[Keybinding],
        additional_args: Sequence[str],
    ) -> tuple[Sequence[FieldTarget], Action | None]:
        parameters = ["wofi", "--dmenu", "-p", "Choose target", *additional_args]

        wofi = run(
            parameters,
            input="\n".join(self._format_targets_from_entry(entry)),
            capture_output=True,
            encoding="utf-8",
        )

        if wofi.returncode == 1:
            return (), Action.CANCEL

        return self._extract_targets(wofi.stdout), None
