"""The example levels files in examples/ are valid and keep the rules they state. No CKAN needed."""
from pathlib import Path

from ckanext.requirement_levels import levels

EXAMPLES = Path(__file__).resolve().parents[3] / "examples"


def test_the_dcat_ap_full_example_loads_and_leaves_out_the_fields_the_schema_requires():
    entries = levels.load_file(str(EXAMPLES / "dcat_ap_full.yaml"))["dataset"]
    assert not {"title", "notes", "name"} & set(entries)
    assert {entry["level"] for entry in entries.values()} == {"recommended", "optional"}
    assert entries["tag_string"]["level"] == "recommended"
    assert entries["creator"]["level"] == "optional"
    assert not any(entry["hidden"] for entry in entries.values())
