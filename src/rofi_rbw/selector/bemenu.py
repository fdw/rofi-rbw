from collections.abc import Sequence
from subprocess import run
from typing import Never

from ..abstractionhelper import is_installed
from ..models.action import Action
from ..models.detailed_entry import DetailedEntry
from ..models.display_field_token import DisplayFieldToken
from ..models.entry import Entry
from ..models.keybinding import Keybinding
from ..models.targets import FieldTarget
from .selector import Selector


class Bemenu(Selector):
    @staticmethod
    def supported() -> bool:
        return is_installed("bemenu")

    @staticmethod
    def name() -> str:
        return "bemenu"

    def show_selection(
        self,
        entries: Sequence[Entry],
        prompt: str,
        show_help_message: bool,
        display_fields: Sequence[DisplayFieldToken],
        keybindings: Sequence[Keybinding],
        additional_args: Sequence[str],
    ) -> tuple[Sequence[Never], Action | None, Entry | None]:
        parameters = ["bemenu", "-p", prompt, *additional_args]

        bemenu = run(
            parameters,
            input="\n".join(self._format_entries(entries, display_fields)),
            capture_output=True,
            encoding="utf-8",
        )
        if bemenu.returncode == 0:
            return (), None, self._find_entry(entries, bemenu.stdout, display_fields)
        else:
            return (), Action.CANCEL, None

    def select_target(
        self,
        entry: DetailedEntry,
        show_help_message: bool,
        keybindings: Sequence[Keybinding],
        additional_args: Sequence[str],
    ) -> tuple[Sequence[FieldTarget], Action | None]:
        parameters = ["bemenu", "-p", "Choose target", *additional_args]

        bemenu = run(
            parameters,
            input="\n".join(self._format_targets_from_entry(entry)),
            capture_output=True,
            encoding="utf-8",
        )

        if bemenu.returncode == 1:
            return (), Action.CANCEL

        return self._extract_targets(bemenu.stdout), None
