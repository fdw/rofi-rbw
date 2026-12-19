from collections.abc import Sequence
from dataclasses import dataclass

from .detailed_entry import DetailedEntry
from .targets import FieldTarget, TypeTarget


@dataclass(frozen=True)
class Card(DetailedEntry):
    cardholder_name: str | None = None
    number: str | None = None
    brand: str | None = None
    exp_month: str | None = None
    exp_year: str | None = None
    code: str | None = None
    notes: str | None = None

    @property
    def default_target(self) -> Sequence[FieldTarget]:
        return [FieldTarget.NUMBER, FieldTarget.EXPIRY, FieldTarget.CODE]

    @property
    def default_autotype_target(self) -> Sequence[FieldTarget | TypeTarget]:
        return [FieldTarget.NUMBER, TypeTarget.TAB, FieldTarget.EXPIRY, TypeTarget.TAB, FieldTarget.CODE]

    def __getitem__(self, target: FieldTarget) -> str | None:
        match target:
            case FieldTarget.NUMBER:
                return self.number
            case FieldTarget.CARDHOLDER:
                return self.cardholder_name
            case FieldTarget.BRAND:
                return self.brand
            case FieldTarget.EXPIRY:
                return f"{self.exp_year:0>4}-{self.exp_month:0>2}"
            case FieldTarget.CODE:
                return self.code
            case _:
                return next(
                    (field.value for field in self.fields if field.key == target.raw.removesuffix(" (field)")), None
                )
