from collections.abc import Sequence
from dataclasses import dataclass

from .action import Action
from .targets import FieldTarget, TypeTarget


@dataclass
class Keybinding:
    shortcut: str
    action: Action | None
    targets: Sequence[FieldTarget | TypeTarget] | None
