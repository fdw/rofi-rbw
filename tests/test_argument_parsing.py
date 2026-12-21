import pytest

from rofi_rbw.argument_parsing import parse_arguments
from rofi_rbw.models.display_field_token import DisplayFieldToken
from rofi_rbw.models.targets import FieldTarget, TypeTarget


def test_parse_arguments_display_fields_default():
    args = parse_arguments([])
    assert args.display_fields == [DisplayFieldToken.NAME_WITH_FOLDER, DisplayFieldToken.USER]


def test_parse_arguments_display_fields_explicit():
    args = parse_arguments(["--display-fields", "name_only", "uri"])
    assert args.display_fields == [DisplayFieldToken.NAME_ONLY, DisplayFieldToken.FIRST_URI]


def test_parse_arguments_no_folder_translates():
    args = parse_arguments(["--no-folder"])
    assert args.display_fields == [DisplayFieldToken.NAME_ONLY, DisplayFieldToken.USER]


def test_parse_arguments_display_fields_overrides_no_folder():
    args = parse_arguments(["--no-folder", "--display-fields", "folder", "user", "uri"])
    assert args.display_fields == [DisplayFieldToken.FOLDER, DisplayFieldToken.USER, DisplayFieldToken.FIRST_URI]


def test_parse_arguments_display_fields_invalid_token():
    with pytest.raises(SystemExit):
        parse_arguments(["--display-fields", "name_only", "bogus"])


def test_parse_arguments_no_folder_warns_deprecation(capsys):
    parse_arguments(["--no-folder"])
    captured = capsys.readouterr()
    assert "--no-folder" in captured.err
    assert "deprecated" in captured.err.lower()


def test_parse_arguments_no_deprecation_warning_without_no_folder(capsys):
    parse_arguments([])
    captured = capsys.readouterr()
    assert "--no-folder" not in captured.err


def test_parse_arguments_no_deprecation_warning_with_display_fields(capsys):
    parse_arguments(["--display-fields", "name_only", "uri"])
    captured = capsys.readouterr()
    assert "--no-folder" not in captured.err


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        ([], 1000),
        (["--action-sequence-delay", "500"], 500),
        (["--action-sequence-delay", "0"], 0),
    ],
)
def test_parse_arguments_action_sequence_delay(argv, expected):
    args = parse_arguments(argv)
    assert args.action_sequence_delay == expected


def test_parse_targets_classifies_control_tokens():
    args = parse_arguments(["--target", "tab", "--target", "username"])
    assert args.targets == (TypeTarget.TAB, FieldTarget.USERNAME)
    assert isinstance(args.targets[0], TypeTarget)
    assert isinstance(args.targets[1], FieldTarget)


def test_parse_keybindings_classifies_targets():
    args = parse_arguments([])
    targets = args.parsed_keybindings[0].targets
    assert targets == (FieldTarget.USERNAME, TypeTarget.TAB, FieldTarget.PASSWORD)
    assert isinstance(targets[0], FieldTarget)
    assert isinstance(targets[1], TypeTarget)


def test_parse_targets_rejects_default(capsys):
    with pytest.raises(SystemExit):
        parse_arguments(["--target", "default"])
    assert '"--target default" is invalid' in capsys.readouterr().err


def test_parse_arguments_search_fields_default():
    args = parse_arguments([])
    assert args.search_fields == [DisplayFieldToken.ALL_URIS]


def test_parse_arguments_search_fields_explicit():
    args = parse_arguments(["--search-fields", "folder", "uri", "all_uris"])
    assert args.search_fields == [DisplayFieldToken.FOLDER, DisplayFieldToken.FIRST_URI, DisplayFieldToken.ALL_URIS]


def test_parse_arguments_display_fields_uris():
    args = parse_arguments(["--display-fields", "name_with_folder", "all_uris"])
    assert args.display_fields == [DisplayFieldToken.NAME_WITH_FOLDER, DisplayFieldToken.ALL_URIS]


def test_parse_arguments_search_fields_empty_disables():
    args = parse_arguments(["--search-fields"])
    assert args.search_fields == []


def test_parse_arguments_search_fields_invalid_token():
    with pytest.raises(SystemExit):
        parse_arguments(["--search-fields", "bogus"])


def test_parse_arguments_search_fields_skips_displayed_fields():
    args = parse_arguments(["--display-fields", "user", "--search-fields", "user", "uri"])
    assert args.search_fields == [DisplayFieldToken.FIRST_URI]
