import os

import ckan.plugins as plugins
from ckan.plugins import toolkit

from ckanext.requirement_levels import cli, helpers, levels


@toolkit.blanket.config_declarations
class RequirementLevelsPlugin(plugins.SingletonPlugin):
    """Shows the fields of a scheming dataset form by level and hides chosen fields. The form keeps every field, so a hidden value is still saved."""

    plugins.implements(plugins.IConfigurer)
    plugins.implements(plugins.IClick)
    plugins.implements(plugins.ITemplateHelpers)
    plugins.implements(plugins.ITranslation)

    def update_config(self, config):
        toolkit.add_template_directory(config, "templates")
        toolkit.add_resource("assets", "requirement_levels")
        # A mistake in the levels file stops CKAN at start, not at the first form that someone opens.
        levels.overrides_for(config.get("ckanext.requirement_levels.file"), strict=True)

    def get_commands(self):
        return [cli.requirement_levels]

    def get_helpers(self):
        return {"requirement_levels_field": helpers.requirement_levels_field}

    # ITranslation: English is the source language; the Swedish catalogues are compiled from i18n/sv and i18n/sv_SE.
    def i18n_directory(self):
        return os.path.join(os.path.dirname(__file__), "i18n")

    def i18n_locales(self):
        return ["sv", "sv_SE"]

    def i18n_domain(self):
        return "ckanext-requirement-levels"
