import os
from pathlib import Path

cache_file = Path(os.environ.get("XDG_CACHE_HOME", "~/.cache")).expanduser() / "rofi-rbw.runcache"

config_home = Path(os.environ.get("XDG_CONFIG_HOME", "~/.config")).expanduser()

config_global = [Path(directory) for directory in os.environ.get("XDG_CONFIG_DIRS", "/etc/xdg").split(":")]

config_file_locations = [str(directory / "rofi-rbw.rc") for directory in [config_home] + config_global]
