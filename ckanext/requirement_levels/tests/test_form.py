"""The dataset form in a real CKAN: every field is in the form, with its level, and a hidden field is still submitted."""
import re

import pytest
from ckan.tests import factories, helpers

pytestmark = [
    pytest.mark.integration,
    pytest.mark.ckan_config("ckan.plugins", "requirement_levels scheming_datasets"),
    pytest.mark.ckan_config("scheming.dataset_schemas", "ckanext.requirement_levels.tests:test_schema.yaml"),
    pytest.mark.usefixtures("with_plugins", "clean_db"),
]


def _wrappers(body):
    """{field name: attributes of its wrapper div} for the dataset form."""
    found = {}
    for match in re.finditer(r'<div class="rl-field"([^>]*)>(.*?)(?=<div class="rl-field"|</form>)', body, re.S):
        names = re.findall(r'name="(\w+)"', match.group(2))
        attributes = dict(re.findall(r'data-([\w-]+)="([^"]*)"', match.group(1)))
        attributes["hidden"] = bool(re.search(r"\shidden(\s|$)", match.group(1)))
        for name in names:
            found.setdefault(name, attributes)
    return found


def _sysadmin():
    user = factories.Sysadmin()
    return user, {"Authorization": factories.APIToken(user=user["name"])["token"]}


@pytest.fixture
def form(app):
    _, headers = _sysadmin()
    return app.get("/dataset/new", headers=headers).get_data(as_text=True)


def test_the_toolbar_has_three_buttons_and_the_required_one_is_fixed(form):
    assert 'class="rl-levels"' in form and "data-show-recommended" in form
    assert len(re.findall(r'data-level-btn="(required|recommended|optional)"', form)) == 3
    assert re.search(r'data-level-btn="required"[^>]*disabled', form)


def test_each_field_has_the_level_from_the_schema_or_the_default(form):
    fields = _wrappers(form)
    assert fields["title"]["level"] == "required"
    assert fields["version"]["level"] == "optional"
    assert fields["provenance"]["level"] == "recommended"
    assert fields["author"]["level"] == "recommended"


def test_a_hidden_field_is_in_the_form_inside_a_hidden_div(form):
    field = _wrappers(form)["internal_note"]
    assert field["hidden"] is True


def test_the_stylesheet_and_script_are_linked(form):
    assert re.search(r"/webassets/requirement_levels/[^\"]*\.css", form)
    assert re.search(r"/webassets/requirement_levels/[^\"]*\.js", form)


def test_a_field_with_a_value_is_marked_so_it_stays_visible(app):
    user, headers = _sysadmin()
    factories.Dataset(name="has-version", title="T", version="1.0", user=user)
    body = app.get("/dataset/edit/has-version", headers=headers).get_data(as_text=True)
    assert _wrappers(body)["version"]["has-value"] == "1"
    assert _wrappers(body)["author"]["has-value"] == "0"


def test_the_file_overrides_the_schema_and_hides_a_field(app, ckan_config, monkeypatch, tmp_path):
    path = tmp_path / "levels.yaml"
    path.write_text("dataset:\n  author: {level: optional, hidden: true}\n  version: required\n", encoding="utf-8")
    monkeypatch.setitem(ckan_config, "ckanext.requirement_levels.file", str(path))
    _, headers = _sysadmin()
    fields = _wrappers(app.get("/dataset/new", headers=headers).get_data(as_text=True))
    assert fields["author"]["level"] == "optional" and fields["author"]["hidden"] is True
    assert fields["version"]["level"] == "required"


def test_a_hidden_field_with_an_error_is_shown(app):
    """contact_email is hidden in the schema, optional, and has a validator that can fail."""
    user, headers = _sysadmin()
    values = _form_values(app.get("/dataset/new", headers=headers).get_data(as_text=True))
    assert _wrappers(app.get("/dataset/new", headers=headers).get_data(as_text=True))["contact_email"]["hidden"] is True
    response = app.post("/dataset/new", data=dict(values, title="x", name="x-1", contact_email="not-an-email", save=""), headers=headers)
    field = _wrappers(response.get_data(as_text=True))["contact_email"]
    assert field["hidden"] is False and field["has-error"] == "1"


def test_a_hidden_field_with_a_value_stays_hidden(app):
    user, headers = _sysadmin()
    factories.Dataset(name="with-note", title="T", internal_note="x", user=user)
    field = _wrappers(app.get("/dataset/edit/with-note", headers=headers).get_data(as_text=True))["internal_note"]
    assert field["has-value"] == "1" and field["hidden"] is True


def test_a_choice_field_is_not_required_because_its_preset_uses_scheming_required(form):
    assert _wrappers(form)["access"]["level"] == "optional"


def test_the_toolbar_is_hidden_until_the_script_has_started(form):
    assert re.search(r'<div class="rl-toolbar" hidden', form)


def test_the_command_lists_the_fields_with_their_level(cli):
    from ckan.cli.cli import ckan
    result = cli.invoke(ckan, ["requirement-levels", "list"])
    lines = {line.split()[0]: line for line in result.output.splitlines() if line.strip() and not line.startswith(("field", "warning", " "))}
    assert result.exit_code == 0, result.output
    assert "required" in lines["title"] and "schema-required" in lines["title"]
    assert "yes" in lines["internal_note"] and "schema" in lines["internal_note"]
    assert "optional" in lines["version"]


def _form_values(body):
    """The text inputs, hidden inputs and textareas of the dataset form, as a browser would submit them."""
    form = re.search(r'<form id="dataset-edit".*?</form>', body, re.S).group(0)
    values = {}
    for tag in re.findall(r"<input\b[^>]*>", form):
        name = re.search(r'name="([^"]+)"', tag)
        kind = re.search(r'type="([^"]+)"', tag)
        if name and (kind.group(1) if kind else "text") in ("text", "hidden"):
            value = re.search(r'value="([^"]*)"', tag)
            values[name.group(1)] = value.group(1) if value else ""
    for name, text in re.findall(r'<textarea\b[^>]*name="([^"]+)"[^>]*>(.*?)</textarea>', form, re.S):
        values[name] = text
    return values


def test_saving_the_form_keeps_the_value_of_a_hidden_field(app):
    user, headers = _sysadmin()
    factories.Dataset(name="keeps-note", title="T", internal_note="keep me", user=user)
    values = _form_values(app.get("/dataset/edit/keeps-note", headers=headers).get_data(as_text=True))
    assert values["internal_note"] == "keep me"
    app.post("/dataset/edit/keeps-note", data=dict(values, title="T2", save=""), headers=headers)
    assert helpers.call_action("package_show", id="keeps-note")["internal_note"] == "keep me"
    assert helpers.call_action("package_show", id="keeps-note")["title"] == "T2"


def test_a_form_that_leaves_the_field_out_clears_it(app):
    """The reason the field is rendered when it is hidden: a form without it clears the value."""
    user, headers = _sysadmin()
    factories.Dataset(name="loses-note", title="T", internal_note="lose me", user=user)
    values = _form_values(app.get("/dataset/edit/loses-note", headers=headers).get_data(as_text=True))
    values.pop("internal_note")
    app.post("/dataset/edit/loses-note", data=dict(values, title="T2", save=""), headers=headers)
    assert not helpers.call_action("package_show", id="loses-note").get("internal_note")
