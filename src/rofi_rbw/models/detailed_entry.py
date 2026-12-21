from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass, field

from rofi_rbw.models.field import Field
from rofi_rbw.models.targets import FieldTarget, TypeTarget, parse_field_or_type_target


@dataclass(frozen=True)
class DetailedEntry(ABC):
    name: str
    folder: str | None = ""
    fields: Sequence[Field] = field(default_factory=tuple)

    @abstractmethod
    def __getitem__(self, target: FieldTarget) -> str | None:
        pass

    @property
    @abstractmethod
    def default_target(self) -> Sequence[FieldTarget]:
        pass

    @property
    @abstractmethod
    def default_autotype_target(self) -> Sequence[FieldTarget | TypeTarget]:
        pass

    @property
    def autotype_sequence(self) -> Sequence[FieldTarget | TypeTarget]:
        sequence = next((field for field in self.fields if field.key == "_autotype"), None)
        if sequence is None:
            return ()

        return [parse_field_or_type_target(target_string) for target_string in sequence.value.strip().split(":")]
