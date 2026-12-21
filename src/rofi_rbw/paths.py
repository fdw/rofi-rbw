import os
from pathlib import Path

xdg_cache_home = os.environ.get("XDG_CACHE_HOME")
if xdg_cache_home:
    cache_file = Path(xdg_cache_home) / "rofi-rbw.runcache"
else:
    cache_file = Path.home() / ".cache" / "rofi-rbw.runcache"

xdg_config_home = os.environ.get("XDG_CONFIG_HOME")
if xdg_config_home:
    config_home = Path(xdg_config_home)
else:
    config_home = Path.home() / ".config"

xdg_config_dirs = os.environ.get("XDG_CONFIG_DIRS")
if xdg_config_dirs:
    config_global = [Path(dir) for dir in xdg_config_dirs.split(":")]
else:
    config_global = [Path("/etc/xdg")]

config_file_locations = [str(directory / "rofi-rbw.rc") for directory in [config_home] + config_global]
