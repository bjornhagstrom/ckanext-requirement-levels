import click
from ckan.plugins import toolkit

from ckanext.requirement_levels import helpers, levels


@click.group("requirement-levels", short_help="Show the level and visibility of the dataset fields.")
def requirement_levels():
    pass


@requirement_levels.command("list")
@click.option("--type", "dataset_type", default="dataset", show_default=True, help="Dataset type of the schema.")
def list_fields(dataset_type):
    """Every dataset field with its level, whether it is hidden, and where that comes from. Warns about mistakes."""
    schema = toolkit.get_action("scheming_dataset_schema_show")({}, {"type": dataset_type})
    fields = schema["dataset_fields"]
    overrides = helpers.overrides()
    names = {field["field_name"] for field in fields}
    click.echo("%-32s %-12s %-7s %s" % ("field", "level", "hidden", "source"))
    for field in fields:
        found = levels.resolve(field, overrides)
        source = found["source"] + (", hidden by %s" % found["hidden_source"] if found["hidden"] else "")
        click.echo("%-32s %-12s %-7s %s" % (field["field_name"], found["level"], "yes" if found["hidden"] else "", source))
        if field.get("field_level") not in (None, *levels.LEVELS):
            click.echo("  warning: %s has field_level %r, which is not one of %s" % (field["field_name"], field["field_level"], ", ".join(levels.LEVELS)), err=True)
        entry = (overrides.get("dataset") or {}).get(field["field_name"])
        if entry and levels.is_required(field):
            click.echo("  warning: %s is required by the schema, so its entry in the file is ignored" % field["field_name"], err=True)
    for name in sorted(set((overrides.get("dataset") or {})) - names):
        click.echo("warning: the file names %r, which is not a field of the schema" % name, err=True)
