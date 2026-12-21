from enum import Enum

from .markers import DEFAULT, ENTRY_TARGETS, MENU, Default, EntryTarget, Menu


class TypeTarget(Enum):
    DELAY = "delay"
    DELAY_SKIP = "delay-skip"
    ENTER = "enter"
    TAB = "tab"
    TAB_SKIP = "tab-skip"

    @property
    def raw(self) -> str:
        return self.value


class FieldTarget:
    __value: str

    USERNAME: "FieldTarget"
    PASSWORD: "FieldTarget"
    TOTP: "FieldTarget"
    NUMBER: "FieldTarget"
    CARDHOLDER: "FieldTarget"
    BRAND: "FieldTarget"
    EXPIRY: "FieldTarget"
    CODE: "FieldTarget"
    TITLE: "FieldTarget"
    FIRST_NAME: "FieldTarget"
    MIDDLE_NAME: "FieldTarget"
    LAST_NAME: "FieldTarget"
    ADDRESS_1: "FieldTarget"
    ADDRESS_2: "FieldTarget"
    ADDRESS_3: "FieldTarget"
    CITY: "FieldTarget"
    STATE: "FieldTarget"
    POSTAL_CODE: "FieldTarget"
    COUNTRY: "FieldTarget"
    PHONE: "FieldTarget"
    EMAIL: "FieldTarget"
    SSN: "FieldTarget"
    LICENSE_NUMBER: "FieldTarget"
    PASSPORT_NUMBER: "FieldTarget"
    NOTES: "FieldTarget"

    def __init__(self, input: str):
        prepared_input = input.strip()
        if prepared_input.lower() in (
            "address 1",
            "address 2",
            "address 3",
            "brand",
            "cardholder",
            "city",
            "code",
            "country",
            "email",
            "expiry",
            "first name",
            "last name",
            "license number",
            "middle name",
            "notes",
            "number",
            "passport number",
            "password",
            "phone",
            "postal code",
            "ssn",
            "state",
            "title",
            "totp",
            "username",
        ) or prepared_input.lower().startswith("uri"):
            self.__value = prepared_input.lower()
        else:
            self.__value = prepared_input

    def is_uri(self) -> bool:
        return self.__value.startswith("uri")

    def uri_index(self) -> int:
        if not self.is_uri():
            raise IndexError()

        if len(self.__value) == 3:
            return 0
        else:
            return int(self.__value[4:]) - 1

    @property
    def raw(self) -> str:
        return self.__value

    def __eq__(self, other: object) -> bool:
        if isinstance(other, FieldTarget):
            return self.__value == other.__value
        return NotImplemented


FieldTarget.USERNAME = FieldTarget("username")
FieldTarget.PASSWORD = FieldTarget("password")
FieldTarget.TOTP = FieldTarget("totp")
FieldTarget.NUMBER = FieldTarget("number")
FieldTarget.CARDHOLDER = FieldTarget("cardholder")
FieldTarget.BRAND = FieldTarget("brand")
FieldTarget.EXPIRY = FieldTarget("expiry")
FieldTarget.CODE = FieldTarget("code")
FieldTarget.TITLE = FieldTarget("title")
FieldTarget.FIRST_NAME = FieldTarget("first name")
FieldTarget.MIDDLE_NAME = FieldTarget("middle name")
FieldTarget.LAST_NAME = FieldTarget("last name")
FieldTarget.ADDRESS_1 = FieldTarget("address 1")
FieldTarget.ADDRESS_2 = FieldTarget("address 2")
FieldTarget.ADDRESS_3 = FieldTarget("address 3")
FieldTarget.CITY = FieldTarget("city")
FieldTarget.STATE = FieldTarget("state")
FieldTarget.POSTAL_CODE = FieldTarget("postal code")
FieldTarget.COUNTRY = FieldTarget("country")
FieldTarget.PHONE = FieldTarget("phone")
FieldTarget.EMAIL = FieldTarget("email")
FieldTarget.SSN = FieldTarget("ssn")
FieldTarget.LICENSE_NUMBER = FieldTarget("license number")
FieldTarget.PASSPORT_NUMBER = FieldTarget("passport number")
FieldTarget.NOTES = FieldTarget("notes")

_CONTROL_TOKENS = frozenset(token.value for token in TypeTarget)


def parse_target(token: str) -> FieldTarget | TypeTarget | Menu | Default | EntryTarget:
    prepared = token.strip()
    if prepared == "menu":
        return MENU
    if prepared == "default":
        return DEFAULT
    if prepared == "entry":
        return ENTRY_TARGETS
    return parse_field_or_type_target(prepared)


def parse_field_or_type_target(token: str) -> FieldTarget | TypeTarget:
    prepared = token.strip()
    if prepared in _CONTROL_TOKENS:
        return TypeTarget(prepared)
    return FieldTarget(prepared)
