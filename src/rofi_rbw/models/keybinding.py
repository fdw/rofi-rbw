from collections.abc import Sequence
from dataclasses import dataclass

from .action import Action
from .markers import Default, EntryTarget, Menu
from .targets import FieldTarget, TypeTarget


@dataclass(frozen=True)
class SyncKeybinding:
    shortcut: str


@dataclass(frozen=True)
class EntryKeybinding:
    shortcut: str
    action: Action | Default
    targets: Sequence[FieldTarget | TypeTarget | Menu | Default | EntryTarget]

    def __post_init__(self) -> None:
        object.__setattr__(self, "targets", tuple(self.targets))


@dataclass(frozen=True)
class MenuKeybinding:
    shortcut: str
    action: Action | Default
