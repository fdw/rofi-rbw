from importlib import metadata
from importlib.metadata import PackageNotFoundError

try:
    __version__ = metadata.version("rofi-rbw")
except PackageNotFoundError:
    __version__ = "dirty"

del metadata
