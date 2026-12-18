from collections.abc import Sequence
from dataclasses import dataclass

from .action import Action
from .targets import TypeTarget


@dataclass
class Keybinding:
    shortcut: str
    action: Action | None
    targets: Sequence[TypeTarget] | None
