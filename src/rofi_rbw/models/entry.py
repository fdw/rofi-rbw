from collections.abc import Sequence
from dataclasses import dataclass, field
from functools import cached_property
from hashlib import sha1

from rofi_rbw.models.EntryType import EntryType


@dataclass(frozen=True)
class Entry:
    name: str
    folder: str
    username: str
    type: EntryType
    uris: Sequence[str] = field(default_factory=tuple)

    @cached_property
    def hashed(self) -> str:
        m = sha1()
        m.update(self.name.encode())
        if self.folder:
            m.update(self.folder.encode())
        if self.username:
            m.update(self.username.encode())
        return m.hexdigest()
