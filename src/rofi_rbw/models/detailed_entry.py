from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass, field

from rofi_rbw.models.field import Field
from rofi_rbw.models.targets import Target, TypeTarget


@dataclass(frozen=True)
class DetailedEntry(ABC):
    name: str
    folder: str | None = ""
    fields: Sequence[Field] = field(default_factory=tuple)

    @abstractmethod
    def __getitem__(self, target: Target) -> str | None:
        pass

    @property
    @abstractmethod
    def default_target(self) -> Sequence[Target]:
        pass

    @property
    @abstractmethod
    def default_autotype_target(self) -> Sequence[TypeTarget]:
        pass

    @property
    def autotype_sequence(self) -> Sequence[TypeTarget] | None:
        sequence = next((field for field in self.fields if field.key == "_autotype"), None)
        if sequence is None:
            return None

        return [TypeTarget(target_string) for target_string in sequence.value.strip().split(":")]
