from collections.abc import Sequence
from dataclasses import dataclass

from .action import Action
from .entry import Entry
from .markers import Default, EntryTarget, Menu
from .targets import FieldTarget, TypeTarget


@dataclass(frozen=True)
class SelectedEntry:
    entry: Entry
    action: Action | Default
    targets: Sequence[FieldTarget | TypeTarget | Menu | Default | EntryTarget]

    def __post_init__(self) -> None:
        object.__setattr__(self, "targets", tuple(self.targets))


@dataclass(frozen=True)
class SelectedTargets:
    targets: Sequence[FieldTarget]
    action: Action | Default

    def __post_init__(self) -> None:
        object.__setattr__(self, "targets", tuple(self.targets))
