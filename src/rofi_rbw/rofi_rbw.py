import time
from collections.abc import Sequence

from .argument_parsing import parse_arguments
from .cache import Cache
from .clipboarder.clipboarder import Clipboarder
from .models.action import Action
from .models.credentials import Credentials
from .models.detailed_entry import DetailedEntry
from .models.entry import Entry
from .models.markers import DEFAULT, DISMISSED, ENTRY_TARGETS, Default, Dismissed, EntryTarget, Menu, Sync
from .models.selection import SelectedEntry, SelectedTargets
from .models.targets import FieldTarget, TypeTarget
from .notifier import Notifier
from .rbw import Rbw
from .selector.selector import Selector
from .typer.typer import Key, Typer


class RofiRbw(object):
    def __init__(self) -> None:
        self.args = parse_arguments()
        self.rbw = Rbw()
        self.selector = Selector.best_option(self.args.selector)
        self.typer = Typer.best_option(self.args.typer)
        self.clipboarder = Clipboarder.best_option(self.args.clipboarder)
        self.notifer = Notifier()
        self.active_window = self.typer.get_active_window()
        self.cache = Cache() if self.args.use_cache else None

    def main(self) -> None:
        while True:
            match self.selector.show_selection(
                self.__fetch_entries(),
                self.args.prompt,
                self.args.show_help,
                self.args.display_fields,
                self.args.search_fields,
                self.args.parsed_keybindings,
                self.args.selector_args,
            ):
                case Dismissed():
                    return
                case Sync():
                    self.rbw.sync()
                case SelectedEntry(entry, action, targets):
                    if self.cache:
                        self.cache.update(entry)

                    detailed_entry = self.rbw.fetch_credentials(entry)

                    outcome = self.__resolve_targets(entry, detailed_entry, targets)
                    if isinstance(outcome, Dismissed):
                        continue

                    resolved, chosen = outcome
                    action = self.__resolve_action(chosen, action)
                    self.__execute_action(
                        detailed_entry, action, self.__resolve_entry_targets(detailed_entry, resolved, action)
                    )
                    return

    def __fetch_entries(self) -> Sequence[Entry]:
        entries = self.rbw.list_entries()
        if self.cache:
            entries = self.cache.sort(entries)
        return entries

    def __resolve_targets(
        self,
        entry: Entry,
        detailed_entry: DetailedEntry,
        targets: Sequence[FieldTarget | TypeTarget | Menu | Default | EntryTarget],
    ) -> tuple[list[FieldTarget | TypeTarget | EntryTarget], Action | Default] | Dismissed:
        resolved: list[FieldTarget | TypeTarget | EntryTarget] = []
        chosen: Action | Default = DEFAULT

        for target in self.__resolve_default_targets(targets):
            match target:
                case FieldTarget() | TypeTarget() | EntryTarget():
                    resolved.append(target)
                case Menu():
                    outcome = self.__resolve_menu(entry, detailed_entry)
                    if isinstance(outcome, Dismissed):
                        return DISMISSED

                    picks, menu_action = outcome
                    if not isinstance(menu_action, Default):
                        chosen = menu_action
                    resolved.extend(picks)

        return resolved, chosen

    def __resolve_default_targets(
        self,
        targets: Sequence[FieldTarget | TypeTarget | Menu | Default | EntryTarget],
    ) -> Sequence[FieldTarget | TypeTarget | Menu | EntryTarget]:
        resolved: list[FieldTarget | TypeTarget | Menu | EntryTarget] = []
        for target in targets:
            if not isinstance(target, Default):
                resolved.append(target)
            elif self.args.targets:
                resolved.extend(self.args.targets)
            else:
                resolved.append(ENTRY_TARGETS)
        return resolved

    def __resolve_menu(
        self,
        entry: Entry,
        detailed_entry: DetailedEntry,
    ) -> tuple[list[FieldTarget], Action | Default] | Dismissed:
        while True:
            match self.selector.select_target(
                detailed_entry, self.args.show_help, self.args.parsed_menu_keybindings, self.args.selector_args
            ):
                case Dismissed():
                    return DISMISSED
                case Sync():
                    self.rbw.sync()
                    detailed_entry = self.rbw.fetch_credentials(entry)
                case SelectedTargets(picks, menu_action):
                    return list(picks), menu_action

    def __resolve_action(self, *choices: Action | Default) -> Action:
        for choice in choices:
            if not isinstance(choice, Default):
                return choice
        return self.args.action

    def __resolve_entry_targets(
        self, detailed_entry: DetailedEntry, targets: Sequence[FieldTarget | TypeTarget | EntryTarget], action: Action
    ) -> list[FieldTarget | TypeTarget]:
        resolved: list[FieldTarget | TypeTarget] = []
        for target in targets:
            if not isinstance(target, EntryTarget):
                resolved.append(target)
            elif action == Action.TYPE:
                resolved.extend(detailed_entry.autotype_sequence or detailed_entry.default_autotype_target)
            else:
                resolved.extend(detailed_entry.default_target)
        return resolved

    def __execute_action(
        self, detailed_entry: DetailedEntry, action: Action, targets: Sequence[FieldTarget | TypeTarget]
    ) -> None:
        match action:
            case Action.TYPE:
                self.__type_targets(detailed_entry, targets)
            case Action.COPY:
                self.__copy_targets(detailed_entry, targets)
            case Action.PRINT:
                print(
                    "\n".join([detailed_entry[target] or "" for target in targets if isinstance(target, FieldTarget)])
                )

    def __type_targets(self, detailed_entry: DetailedEntry, targets: Sequence[FieldTarget | TypeTarget]):
        previous_empty = False
        for target in targets:
            if isinstance(target, TypeTarget):
                match target:
                    case TypeTarget.DELAY:
                        time.sleep(self.args.action_sequence_delay / 1000)
                    case TypeTarget.DELAY_SKIP:
                        if not previous_empty:
                            time.sleep(self.args.action_sequence_delay / 1000)
                    case TypeTarget.ENTER:
                        self.typer.press_key(Key.ENTER)
                    case TypeTarget.TAB:
                        self.typer.press_key(Key.TAB)
                    case TypeTarget.TAB_SKIP:
                        if not previous_empty:
                            self.typer.press_key(Key.TAB)
            else:
                value = detailed_entry[target] or ""
                previous_empty = not value
                self.typer.type_characters(value, self.args.start_delay, self.args.key_delay, self.active_window)
        if FieldTarget.PASSWORD in targets and isinstance(detailed_entry, Credentials) and detailed_entry.totp != "":
            self.clipboarder.copy_to_clipboard(detailed_entry.totp)
            if self.args.use_notify_send:
                self.notifer.notify("totp copied to clipboard")

    def __copy_targets(self, detailed_entry: DetailedEntry, targets: Sequence[FieldTarget | TypeTarget]):
        previous_empty = False
        for target in targets:
            if isinstance(target, TypeTarget):
                if target is TypeTarget.DELAY:
                    time.sleep(self.args.action_sequence_delay / 1000)
                elif target is TypeTarget.DELAY_SKIP:
                    if not previous_empty:
                        time.sleep(self.args.action_sequence_delay / 1000)
            else:
                value = detailed_entry[target]
                if not value:
                    previous_empty = True
                    continue
                previous_empty = False
                self.clipboarder.copy_to_clipboard(value)

                if self.args.use_notify_send:
                    self.notifer.notify(f"{target.raw} copied to clipboard")

        if len(targets) == 1 and targets[0] == FieldTarget.PASSWORD:
            self.clipboarder.clear_clipboard_after(self.args.clear)
