import re
from abc import ABC, abstractmethod
from collections.abc import Sequence
from html import unescape

from ..models.action import Action
from ..models.card import Card
from ..models.credentials import Credentials
from ..models.detailed_entry import DetailedEntry
from ..models.display_field_token import DisplayFieldToken
from ..models.entry import Entry
from ..models.identity import Identity
from ..models.keybinding import EntryKeybinding, MenuKeybinding, SyncKeybinding
from ..models.markers import Default, Dismissed, EntryTarget, Menu, Sync
from ..models.note import Note
from ..models.selection import SelectedEntry, SelectedTargets
from ..models.targets import FieldTarget


class Selector(ABC):
    @staticmethod
    def best_option(name: str | None = None) -> "Selector":
        from .bemenu import Bemenu
        from .dmenu import DMenu
        from .fuzzel import Fuzzel
        from .hyprlauncher import Hyprlauncher
        from .rofi import Rofi
        from .tofi import Tofi
        from .wofi import Wofi

        available_selectors = [Rofi, Wofi, Fuzzel, Bemenu, Tofi, Hyprlauncher, DMenu]

        if name is not None:
            try:
                return next(selector for selector in available_selectors if selector.name() == name)()
            except StopIteration:
                raise NoSelectorFoundException()
        else:
            try:
                return next(selector for selector in available_selectors if selector.supported())()
            except StopIteration:
                raise NoSelectorFoundException()

    @staticmethod
    @abstractmethod
    def supported() -> bool:
        pass

    @staticmethod
    @abstractmethod
    def name() -> str:
        pass

    @abstractmethod
    def show_selection(
        self,
        entries: Sequence[Entry],
        prompt: str,
        show_help_message: bool,
        display_fields: Sequence[DisplayFieldToken],
        search_fields: Sequence[DisplayFieldToken],
        keybindings: Sequence[SyncKeybinding | EntryKeybinding],
        additional_args: Sequence[str],
    ) -> Dismissed | Sync | SelectedEntry:
        pass

    def _format_entries(self, entries: Sequence[Entry], display_fields: Sequence[DisplayFieldToken]) -> Sequence[str]:
        def unescaped_ljust(s: str, width: int, fillchar: str = " ") -> str:
            return s.ljust(len(s) + width - len(unescape(s)), fillchar)

        number_tokens = len(display_fields)
        formatted_entries = [[self._format_field(entry, token) for token in display_fields] for entry in entries]
        max_lengths = [
            max(len(unescape(field)) for field in pivoted_fields) for pivoted_fields in zip(*formatted_entries)
        ]

        return [
            "  ".join(
                [unescaped_ljust(entry[field_index], max_lengths[field_index]) for field_index in range(number_tokens)]
            )
            for entry in formatted_entries
        ]

    def _extract_field(self, entry: Entry, token: DisplayFieldToken) -> str:
        match token:
            case DisplayFieldToken.NAME_ONLY:
                return entry.name
            case DisplayFieldToken.NAME_WITH_FOLDER:
                return f"{entry.folder}/{entry.name}" if entry.folder else entry.name
            case DisplayFieldToken.FOLDER:
                return entry.folder
            case DisplayFieldToken.USER:
                return entry.username
            case DisplayFieldToken.FIRST_URI:
                return entry.uris[0] if entry.uris else ""
            case DisplayFieldToken.ALL_URIS:
                return " ".join(entry.uris)

    def _find_entry(
        self, entries: Sequence[Entry], formatted_string: str, display_fields: Sequence[DisplayFieldToken]
    ) -> Entry:
        pattern = f"^{' {2,}'.join(f'(?P<{token.name.lower()}>.*?)' for token in display_fields)}$"
        match = re.compile(pattern).search(formatted_string)
        assert match is not None

        return next(
            entry
            for entry in entries
            if all(
                self._format_field(entry, token) == match.group(token.name.lower()).strip() for token in display_fields
            )
        )

    def _format_action_and_targets(self, keybinding: SyncKeybinding | EntryKeybinding | MenuKeybinding) -> str:
        match keybinding:
            case SyncKeybinding():
                return "Sync logins"
            case EntryKeybinding(targets=targets) if any(isinstance(target, Menu) for target in targets):
                return "Menu"
            case EntryKeybinding(action=action, targets=targets):
                action_word = action.value.title() if isinstance(action, Action) else "Default"
                target_words = [
                    target.raw for target in targets if not isinstance(target, (Default, EntryTarget, Menu))
                ]
                if target_words:
                    return f"{action_word} {', '.join(target_words)}"
                return action_word
            case MenuKeybinding(action=action):
                return action.value.title() if isinstance(action, Action) else "Default"

    @abstractmethod
    def select_target(
        self,
        entry: DetailedEntry,
        show_help_message: bool,
        keybindings: Sequence[SyncKeybinding | MenuKeybinding],
        additional_args: Sequence[str],
    ) -> Dismissed | Sync | SelectedTargets:
        pass

    def _format_targets_from_entry(self, entry: DetailedEntry) -> Sequence[str]:
        match entry:
            case Credentials():
                return self._format_targets_from_credential(entry)
            case Card():
                return self._format_targets_from_card(entry)
            case Note():
                return self._format_targets_from_note(entry)
            case Identity():
                return self._format_targets_from_identity(entry)
            case _:
                return []

    def _format_targets_from_credential(self, credentials: Credentials) -> Sequence[str]:
        targets = []
        if credentials.username:
            targets.append(f"Username: {credentials.username}")
        if credentials.password:
            targets.append(f"Password: {credentials.password[0]}{'*' * (len(credentials.password) - 1)}")
        if credentials.has_totp:
            targets.append(f"TOTP: {credentials.totp}")
        if credentials.notes:
            targets.append(f"Notes: {credentials.notes}")
        if len(credentials.uris) == 1:
            targets.append(f"URI: {credentials.uris[0]}")
        else:
            for key, value in enumerate(credentials.uris):
                targets.append(f"URI {key + 1}: {value}")
        for field in credentials.fields:
            targets.append(f"{self._format_further_item_name(field.key)}: {field.masked_string()}")

        return targets

    def _format_targets_from_card(self, card: Card) -> Sequence[str]:
        targets = []
        if card.number:
            targets.append(f"Number: {card.number}")
        if card.cardholder_name:
            targets.append(f"Cardholder: {card.cardholder_name}")
        if card.brand:
            targets.append(f"Brand: {card.brand}")
        if card.exp_month and card.exp_year:
            targets.append(f"Expiry: {card.exp_year:0>4}-{card.exp_month:0>2}")
        if card.code:
            targets.append(f"Code: {card.code[0]}{'*' * (len(card.code) - 1)}")
        if card.notes:
            targets.append(f"Notes: {card.notes}")
        for field in card.fields:
            targets.append(f"{self._format_further_item_name(field.key)}: {field.masked_string()}")

        return targets

    def _format_targets_from_note(self, note: Note) -> Sequence[str]:
        targets = []
        if note.notes:
            value = note.notes.replace("\n", "|")
            targets.append(f"Notes: {value}")
        for field in note.fields:
            targets.append(f"{self._format_further_item_name(field.key)}: {field.masked_string()}")

        return targets

    def _format_targets_from_identity(self, identity: Identity) -> Sequence[str]:
        targets = []
        if identity.title:
            targets.append(f"Title: {identity.title}")
        if identity.first_name:
            targets.append(f"First name: {identity.first_name}")
        if identity.middle_name:
            targets.append(f"Middle name: {identity.middle_name}")
        if identity.last_name:
            targets.append(f"Last name: {identity.last_name}")
        if identity.username:
            targets.append(f"Username: {identity.username}")
        if identity.email:
            targets.append(f"Email: {identity.email}")
        if identity.phone:
            targets.append(f"Phone: {identity.phone}")
        if identity.address1:
            targets.append(f"Address 1: {identity.address1}")
        if identity.address2:
            targets.append(f"Address 2: {identity.address2}")
        if identity.address3:
            targets.append(f"Address 3: {identity.address3}")
        if identity.city:
            targets.append(f"City: {identity.city}")
        if identity.state:
            targets.append(f"State: {identity.state}")
        if identity.postal_code:
            targets.append(f"Postal code: {identity.postal_code}")
        if identity.country:
            targets.append(f"Country: {identity.country}")
        if identity.ssn:
            targets.append(f"SSN: {identity.ssn[0]}{'*' * (len(identity.ssn) - 1)}")
        if identity.license_number:
            targets.append(f"License number: {identity.license_number[0]}{'*' * (len(identity.license_number) - 1)}")
        if identity.passport_number:
            targets.append(f"Passport number: {identity.passport_number[0]}{'*' * (len(identity.passport_number) - 1)}")
        if identity.notes:
            value = identity.notes.replace("\n", "|")
            targets.append(f"Notes: {value}")
        for field in identity.fields:
            targets.append(f"{self._format_further_item_name(field.key)}: {field.masked_string()}")

        return targets

    def _format_further_item_name(self, key: str) -> str:
        if key.lower() in ["username", "password", "totp"] or re.match(r"^URI \d+$", key):
            return f"{key} (field)"
        return key

    def _search_terms(self, entry: Entry, search_fields: Sequence[DisplayFieldToken]) -> str:
        return " ".join(self._extract_field(entry, token) for token in search_fields)

    def _format_field(self, entry: Entry, token: DisplayFieldToken) -> str:
        return self._extract_field(entry, token)

    def _extract_targets(self, output: str) -> Sequence[FieldTarget]:
        return [FieldTarget(line.split(":")[0]) for line in output.strip().split("\n")]


class NoSelectorFoundException(Exception):
    def __str__(self) -> str:
        return "Could not find a valid way to show the selection. Please check the required dependencies."
