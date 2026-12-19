from collections.abc import Sequence
from dataclasses import dataclass, field
from subprocess import run

from .detailed_entry import DetailedEntry
from .field import Field
from .targets import FieldTarget, TypeTarget


@dataclass(frozen=True)
class Credentials(DetailedEntry):
    username: str | None = ""
    password: str | None = ""
    has_totp: bool = False
    notes: str | None = ""
    uris: Sequence[str] = field(default_factory=tuple)
    fields: Sequence[Field] = field(default_factory=tuple)

    def __getitem__(self, target: FieldTarget) -> str | None:
        match target:
            case FieldTarget.USERNAME:
                return self.username
            case FieldTarget.PASSWORD:
                return self.password
            case FieldTarget.TOTP:
                return self.totp
            case FieldTarget.NOTES:
                return self.notes
            case _ if target.is_uri():
                return self.uris[target.uri_index()]
            case _:
                return next(
                    (field.value for field in self.fields if field.key == target.raw.removesuffix(" (field)")), None
                )

    @property
    def default_target(self) -> Sequence[FieldTarget]:
        return [FieldTarget.USERNAME, FieldTarget.PASSWORD]

    @property
    def default_autotype_target(self) -> Sequence[FieldTarget | TypeTarget]:
        return [FieldTarget.USERNAME, TypeTarget.TAB, FieldTarget.PASSWORD]

    @property
    def totp(self):
        if not self.has_totp:
            return ""

        command = ["rbw", "code", self.name]
        if self.username:
            command.extend([self.username])
        if self.folder:
            command.extend(["--folder", self.folder])
        return run(command, capture_output=True, encoding="utf-8").stdout.strip()
