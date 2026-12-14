from ckan.plugins import toolkit

from ckanext.requirement_levels import levels


def overrides():
    return levels.overrides_for(toolkit.config.get("ckanext.requirement_levels.file"))


def requirement_levels_field(field, entity="dataset"):
    """{"level", "hidden", "source", "hidden_source"} for a field of the dataset schema."""
    return levels.resolve(field, overrides(), entity)
