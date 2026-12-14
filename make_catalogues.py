"""Builds the Swedish catalogues (sv, sv_SE) from the extracted template and compiles them.

Run from the extension's directory after `pybabel extract` (see README, "Translations"):
    python make_catalogues.py
The Swedish texts are kept here so that the .po files can always be rebuilt from the template.
"""
import copy
from datetime import datetime, timezone
from pathlib import Path

from babel.messages.mofile import write_mo
from babel.messages.pofile import read_po, write_po

I18N = Path(__file__).parent / "ckanext" / "requirement_levels" / "i18n"
DOMAIN = "ckanext-requirement-levels"

SWEDISH = {
    "Show fields by level": "Visa fält efter nivå",
    "Required fields are always shown": "Obligatoriska fält visas alltid",
    "Required": "Obligatoriska",
    "Recommended": "Rekommenderade",
    "Optional": "Valfria",
}
PLURALS = {}


def build():
    with (I18N / f"{DOMAIN}.pot").open("rb") as f:
        template = read_po(f)
    template.locale = None
    catalogue = copy.deepcopy(template)
    catalogue.locale = "sv"
    for message in catalogue:
        if not message.id:
            continue
        if isinstance(message.id, tuple):
            singular, plural = PLURALS[message.id[0]]
            message.string = (singular, plural)
        else:
            message.string = SWEDISH[message.id]
    catalogue.fuzzy = False
    catalogue.version = "0.1.0"
    catalogue.msgid_bugs_address = "bjorn@hagstrom.nu"
    catalogue.last_translator = "Bjorn Hagstrom <bjorn@hagstrom.nu>"
    catalogue.language_team = "Swedish"
    catalogue.revision_date = datetime.now(timezone.utc)
    catalogue.header_comment = "# Swedish translations for ckanext-requirement-levels.\n# Copyright (C) 2026 Bjorn Hagstrom\n# This file is distributed under the same license as the ckanext-requirement-levels project."
    for language in ("sv", "sv_SE"):
        folder = I18N / language / "LC_MESSAGES"
        folder.mkdir(parents=True, exist_ok=True)
        copy_ = copy.deepcopy(catalogue)
        copy_.locale = language
        with (folder / f"{DOMAIN}.po").open("wb") as f:
            write_po(f, copy_, width=140)
        with (folder / f"{DOMAIN}.mo").open("wb") as f:
            write_mo(f, copy_)


if __name__ == "__main__":
    build()
