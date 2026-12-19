from collections.abc import Sequence
from dataclasses import dataclass, field

from .detailed_entry import DetailedEntry
from .field import Field
from .targets import FieldTarget, TypeTarget


@dataclass(frozen=True)
class Note(DetailedEntry):
    notes: str | None = ""
    fields: Sequence[Field] = field(default_factory=tuple)

    def __getitem__(self, target: FieldTarget) -> str | None:
        if target == FieldTarget.NOTES:
            return self.notes
        else:
            return next(
                (field.value for field in self.fields if field.key == target.raw.removesuffix(" (field)")), None
            )

    @property
    def default_target(self) -> Sequence[FieldTarget]:
        return [FieldTarget.NOTES]

    @property
    def default_autotype_target(self) -> Sequence[FieldTarget | TypeTarget]:
        return [FieldTarget.NOTES]
