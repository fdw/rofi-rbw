from collections.abc import Sequence
from dataclasses import dataclass

from .detailed_entry import DetailedEntry
from .targets import FieldTarget, TypeTarget


@dataclass(frozen=True)
class Identity(DetailedEntry):
    title: str | None = None
    first_name: str | None = None
    middle_name: str | None = None
    last_name: str | None = None
    address1: str | None = None
    address2: str | None = None
    address3: str | None = None
    city: str | None = None
    state: str | None = None
    postal_code: str | None = None
    country: str | None = None
    phone: str | None = None
    email: str | None = None
    ssn: str | None = None
    license_number: str | None = None
    passport_number: str | None = None
    username: str | None = None
    notes: str | None = None

    @property
    def default_target(self) -> Sequence[FieldTarget]:
        return [FieldTarget.FIRST_NAME, FieldTarget.LAST_NAME]

    @property
    def default_autotype_target(self) -> Sequence[FieldTarget | TypeTarget]:
        return [FieldTarget.FIRST_NAME, TypeTarget.TAB, FieldTarget.LAST_NAME]

    def __getitem__(self, target: FieldTarget) -> str | None:
        match target:
            case FieldTarget.TITLE:
                return self.title
            case FieldTarget.FIRST_NAME:
                return self.first_name
            case FieldTarget.MIDDLE_NAME:
                return self.middle_name
            case FieldTarget.LAST_NAME:
                return self.last_name
            case FieldTarget.USERNAME:
                return self.username
            case FieldTarget.EMAIL:
                return self.email
            case FieldTarget.PHONE:
                return self.phone
            case FieldTarget.ADDRESS_1:
                return self.address1
            case FieldTarget.ADDRESS_2:
                return self.address2
            case FieldTarget.ADDRESS_3:
                return self.address3
            case FieldTarget.CITY:
                return self.city
            case FieldTarget.STATE:
                return self.state
            case FieldTarget.POSTAL_CODE:
                return self.postal_code
            case FieldTarget.COUNTRY:
                return self.country
            case FieldTarget.SSN:
                return self.ssn
            case FieldTarget.LICENSE_NUMBER:
                return self.license_number
            case FieldTarget.PASSPORT_NUMBER:
                return self.passport_number
            case FieldTarget.NOTES:
                return self.notes
            case _:
                return next(
                    (field.value for field in self.fields if field.key == target.raw.removesuffix(" (field)")), None
                )
