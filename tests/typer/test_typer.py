from rofi_rbw.typer.typer import Typer


def test_best_option_by_name_finds_typer():
    assert Typer.best_option("wtype").name() == "wtype"
