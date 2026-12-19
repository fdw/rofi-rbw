import time
from collections.abc import Sequence

from .argument_parsing import parse_arguments
from .cache import Cache
from .clipboarder.clipboarder import Clipboarder
from .models.action import Action
from .models.credentials import Credentials
from .models.detailed_entry import DetailedEntry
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

    def main(self) -> None:
        entries = self.rbw.list_entries()

        if self.args.use_cache:
            cache = Cache()
            entries = cache.sorted(entries)

        (selected_targets, selected_action, selected_entry) = self.selector.show_selection(
            entries,
            self.args.prompt,
            self.args.show_help,
            self.args.display_fields,
            self.args.parsed_keybindings,
            self.args.selector_args,
        )

        if selected_action == Action.SYNC:
            self.rbw.sync()
            (selected_targets, selected_action, selected_entry) = self.selector.show_selection(
                self.rbw.list_entries(),
                self.args.prompt,
                self.args.show_help,
                self.args.display_fields,
                self.args.parsed_keybindings,
                self.args.selector_args,
            )

        if selected_action == Action.CANCEL:
            return

        entry = self.rbw.fetch_credentials(selected_entry)

        if self.args.use_cache:
            cache.update(selected_entry)

        if selected_targets is not None:
            self.args.targets = selected_targets

        if selected_action is not None:
            self.args.action = selected_action

        if self.args.targets is not None and FieldTarget.MENU in self.args.targets:
            targets, action = self.__show_target_menu(
                entry,
                self.args.show_help,
            )
            self.args.targets = targets
            if action is not None:
                self.args.action = action

        self.__execute_action(entry)

    def __show_target_menu(
        self, entry: DetailedEntry, show_help_message: bool
    ) -> tuple[Sequence[FieldTarget] | None, Action | None]:
        targets, action = self.selector.select_target(
            entry, show_help_message, self.args.parsed_menu_keybindings, additional_args=self.args.selector_args
        )

        if action == Action.CANCEL:
            self.main()
            exit(0)

        return targets, action

    def __execute_action(self, detailed_entry: DetailedEntry) -> None:
        targets = self.__configure_targets(detailed_entry)
        match self.args.action:
            case Action.TYPE:
                self.__type_targets(detailed_entry, targets)
            case Action.COPY:
                self.__copy_targets(detailed_entry, targets)
            case Action.PRINT:
                print("\n".join([detailed_entry[target] for target in targets if isinstance(target, FieldTarget)]))

    def __configure_targets(self, detailed_entry: DetailedEntry) -> Sequence[FieldTarget | TypeTarget]:
        if self.args.targets:
            return self.args.targets

        if self.args.action == Action.TYPE:
            return detailed_entry.autotype_sequence or detailed_entry.default_autotype_target

        return detailed_entry.default_target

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
                value = detailed_entry[target]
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
                previous_empty = not value
                if previous_empty:
                    continue
                self.clipboarder.copy_to_clipboard(value)

                if self.args.use_notify_send:
                    self.notifer.notify(f"{target.raw} copied to clipboard")

        if len(targets) == 1 and targets[0] == FieldTarget.PASSWORD:
            self.clipboarder.clear_clipboard_after(self.args.clear)
