"""The level of a field: precedence, the file's format and its mistakes. No CKAN needed."""
import pytest

from ckanext.requirement_levels import levels


def _file(tmp_path, text):
    path = tmp_path / "levels.yaml"
    path.write_text(text, encoding="utf-8")
    return str(path)


def test_a_field_without_a_level_is_recommended_and_visible():
    assert levels.resolve({"field_name": "x"}) == {"level": "recommended", "hidden": False, "source": "default", "hidden_source": None}


def test_the_schema_key_sets_the_level_and_hidden():
    found = levels.resolve({"field_name": "x", "field_level": "optional", "field_hidden": True})
    assert (found["level"], found["hidden"], found["source"], found["hidden_source"]) == ("optional", True, "schema", "schema")


def test_an_unknown_level_in_the_schema_is_ignored():
    assert levels.resolve({"field_name": "x", "field_level": "important"})["source"] == "default"


def test_the_file_overrides_the_schema(tmp_path):
    overrides = levels.load_file(_file(tmp_path, "dataset:\n  x: {level: required, hidden: false}\n"))
    found = levels.resolve({"field_name": "x", "field_level": "optional", "field_hidden": True}, overrides)
    assert (found["level"], found["hidden"], found["source"]) == ("required", False, "file")


def test_a_file_entry_with_only_hidden_keeps_the_schema_level(tmp_path):
    overrides = levels.load_file(_file(tmp_path, "dataset:\n  x: {hidden: true}\n"))
    found = levels.resolve({"field_name": "x", "field_level": "optional"}, overrides)
    assert (found["level"], found["source"], found["hidden"], found["hidden_source"]) == ("optional", "schema", True, "file")


@pytest.mark.parametrize("field", [
    {"field_name": "x", "required": True},
    {"field_name": "x", "validators": "not_empty unicode_safe"},
    {"field_name": "x", "validators": ["not_empty"]},
])
def test_a_field_the_schema_requires_is_required_and_never_hidden(tmp_path, field):
    overrides = levels.load_file(_file(tmp_path, "dataset:\n  x: {level: optional, hidden: true}\n"))
    found = levels.resolve(dict(field, field_hidden=True), overrides)
    assert (found["level"], found["hidden"], found["source"]) == ("required", False, "schema-required")


def test_a_string_entry_is_a_level(tmp_path):
    assert levels.load_file(_file(tmp_path, "dataset:\n  x: optional\n")) == {"dataset": {"x": {"level": "optional", "hidden": None}}}


@pytest.mark.parametrize("text,message", [
    ("group:\n  x: optional\n", "unknown entity"),
    ("dataset:\n  x: important\n", "level must be one of"),
    ("dataset:\n  x: {hidden: yes please}\n", "hidden must be true or false"),
    ("dataset:\n  x: {colour: red}\n", "must be a level or a mapping"),
    ("dataset:\n  x: {}\n", "must be a level or a mapping"),
    ("dataset: [a, b]\n", "must map field names"),
    ("- a\n- b\n", "top level must be a mapping"),
])
def test_a_mistake_in_the_file_is_an_error_that_says_where(tmp_path, text, message):
    with pytest.raises(ValueError, match=message):
        levels.load_file(_file(tmp_path, text))


def test_a_missing_file_is_an_error(tmp_path):
    with pytest.raises(ValueError, match="no such file"):
        levels.load_file(str(tmp_path / "nothing.yaml"))


def test_an_edited_file_is_read_again(tmp_path):
    import os
    path = _file(tmp_path, "dataset:\n  x: optional\n")
    assert levels.overrides_for(path)["dataset"]["x"]["level"] == "optional"
    with open(path, "w", encoding="utf-8") as f:
        f.write("dataset:\n  x: required\n")
    os.utime(path, (1, 1))
    assert levels.overrides_for(path)["dataset"]["x"]["level"] == "required"


def test_no_file_means_no_overrides():
    assert levels.overrides_for("") == {}
    assert levels.overrides_for(None) == {}


def test_scheming_required_alone_does_not_make_a_field_required(tmp_path):
    """The presets select, radio and date use scheming_required, which is not_empty only when `required` is set."""
    overrides = levels.load_file(_file(tmp_path, "dataset:\n  x: {level: optional, hidden: true}\n"))
    found = levels.resolve({"field_name": "x", "validators": "scheming_required scheming_choices"}, overrides)
    assert (found["level"], found["hidden"], found["source"]) == ("optional", True, "file")


def test_a_mistake_made_while_ckan_runs_keeps_the_last_good_file(tmp_path):
    import logging
    import os
    messages = []

    class Collect(logging.Handler):
        def emit(self, record):
            messages.append(record.getMessage())

    handler = Collect()
    levels.log.disabled = False  # CKAN's logging set-up disables loggers that exist before it runs
    levels.log.addHandler(handler)
    try:
        path = _file(tmp_path, "dataset:\n  x: optional\n")
        assert levels.overrides_for(path, strict=True)["dataset"]["x"]["level"] == "optional"
        with open(path, "w", encoding="utf-8") as f:
            f.write("dataset: [x\n")
        os.utime(path, (2, 2))
        assert levels.overrides_for(path)["dataset"]["x"]["level"] == "optional"
        assert levels.overrides_for(path)["dataset"]["x"]["level"] == "optional"
    finally:
        levels.log.removeHandler(handler)
    assert len(messages) == 1 and "keeping the last good version" in messages[0]


def test_a_mistake_at_start_is_an_error(tmp_path):
    with pytest.raises(ValueError):
        levels.overrides_for(_file(tmp_path, "dataset:\n  x: important\n"), strict=True)
