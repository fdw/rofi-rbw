from collections.abc import Sequence
from math import floor

from .models.entry import Entry
from .paths import cache_file


class Cache:
    def __init__(self):
        cache_file.parent.mkdir(exist_ok=True)
        self.cache = dict()

    def sort(self, entries: Sequence[Entry]) -> Sequence[Entry]:
        hashed_entries = {entry.hashed: entry for entry in entries}
        sorted_entries = []

        if cache_file.exists():
            with cache_file.open() as f:
                for line in f:
                    stripped_line = line.strip()
                    if stripped_line:
                        amount, hashed = stripped_line.split(" ", maxsplit=1)
                        try:
                            sorted_entries.append(hashed_entries.pop(hashed))
                            self.cache[hashed] = int(amount)
                        except KeyError:
                            pass

        return [*sorted_entries, *hashed_entries.values()]

    def update(self, entry: Entry):
        self.cache[entry.hashed] = self.cache.get(entry.hashed, 0) + 1.1

        temp_file = cache_file.with_name(cache_file.name + ".tmp")
        with temp_file.open("w") as f:
            for hashed, n in sorted(self.cache.items(), key=lambda i: i[1], reverse=True):
                f.write(f"{floor(n)} {hashed}\n")
        temp_file.rename(cache_file)
