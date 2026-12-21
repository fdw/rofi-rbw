from rofi_rbw.models.credentials import Credentials
from rofi_rbw.models.display_field_token import DisplayFieldToken
from rofi_rbw.models.entry import Entry
from rofi_rbw.models.EntryType import EntryType

default_entry = Entry(
    name="github",
    folder="personal",
    username="user",
    type=EntryType.LOGIN,
    uris=["https://github.com", "https://second.com"],
)
second_entry = Entry(name="site", folder="", username="longeruser", type=EntryType.LOGIN, uris=["https://example.com"])
plain_credentials = Credentials("test", "", [], "user", "pass", False, "", [])
entries = [default_entry, second_entry]
tokens = [DisplayFieldToken.NAME_WITH_FOLDER, DisplayFieldToken.USER]
