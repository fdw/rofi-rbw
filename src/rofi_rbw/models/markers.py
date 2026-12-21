from dataclasses import dataclass


@dataclass(frozen=True)
class Dismissed:
    pass


@dataclass(frozen=True)
class Sync:
    pass


@dataclass(frozen=True)
class Default:
    pass


@dataclass(frozen=True)
class EntryTarget:
    pass


@dataclass(frozen=True)
class Menu:
    pass


DISMISSED = Dismissed()
SYNC = Sync()
DEFAULT = Default()
ENTRY_TARGETS = EntryTarget()
MENU = Menu()
