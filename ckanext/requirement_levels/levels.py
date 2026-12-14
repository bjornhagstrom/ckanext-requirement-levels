"""Which level a form field has, and whether it is hidden.

Order of precedence: a field the schema requires is always required and never hidden; then the levels file
(ckanext.requirement_levels.file); then the field_level and field_hidden keys of the schema; then the default level.
"""
import logging
import os

import yaml

log = logging.getLogger(__name__)

LEVELS = ("required", "recommended", "optional")
DEFAULT_LEVEL = "recommended"
ENTITY_TYPES = ("dataset",)
REQUIRING_VALIDATORS = ("not_empty",)
_cache = {}


def load_file(path):
    """The overrides in a levels file as {entity: {field_name: {"level": ..., "hidden": ...}}}; a mistake raises ValueError."""
    if not os.path.isfile(path):
        raise ValueError("ckanext.requirement_levels.file: no such file: %s" % path)
    with open(path, encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    if not isinstance(raw, dict):
        raise ValueError("%s: the top level must be a mapping with the key 'dataset'" % path)
    overrides = {}
    for entity, fields in raw.items():
        if entity not in ENTITY_TYPES:
            raise ValueError("%s: unknown entity %r (only %s)" % (path, entity, ", ".join(ENTITY_TYPES)))
        if not isinstance(fields, dict):
            raise ValueError("%s: %s must map field names to a level or to {level, hidden}" % (path, entity))
        overrides[entity] = {name: _parse_entry(path, entity, name, entry) for name, entry in fields.items()}
    return overrides


def _parse_entry(path, entity, name, entry):
    where = "%s: %s.%s" % (path, entity, name)
    if isinstance(entry, str):
        entry = {"level": entry}
    if not isinstance(entry, dict) or not entry or set(entry) - {"level", "hidden"}:
        raise ValueError("%s must be a level or a mapping with level and/or hidden" % where)
    level = entry.get("level")
    if level is not None and level not in LEVELS:
        raise ValueError("%s: level must be one of %s, not %r" % (where, ", ".join(LEVELS), level))
    hidden = entry.get("hidden")
    if hidden is not None and not isinstance(hidden, bool):
        raise ValueError("%s: hidden must be true or false, not %r" % (where, hidden))
    return {"level": level, "hidden": hidden}


def overrides_for(path, strict=False):
    """The overrides of a file; re-read when the file changes, so an edit needs no restart.

    A mistake found when CKAN starts (strict) raises. A mistake made later, while CKAN runs, is logged and the
    last good version stays in use, so a bad edit does not break every dataset form.
    """
    if not path:
        return {}
    stamp = os.stat(path).st_mtime if os.path.isfile(path) else None
    cached = _cache.get(path)
    if cached and cached[0] == stamp:
        return cached[1]
    try:
        overrides = load_file(path)
    except (ValueError, yaml.YAMLError) as error:
        if strict or not cached:
            raise
        log.error("%s: keeping the last good version of the levels file: %s", path, error)
        overrides = cached[1]
    _cache[path] = (stamp, overrides)
    return overrides


def is_required(field):
    """True for a field the schema requires. Such a field cannot be left out of the form, so it is never hidden.

    `required: true` and the validator `not_empty` count. `scheming_required` does not: it is `not_empty` only
    when `required` is set, and the presets select, radio and date use it for fields that are optional.
    """
    if field.get("required"):
        return True
    validators = field.get("validators") or ""
    if isinstance(validators, str):
        validators = validators.split()
    return any(name in REQUIRING_VALIDATORS for name in validators)


def resolve(field, overrides=None, entity="dataset"):
    """{"level", "hidden", "source"} for a schema field; source says where the level came from."""
    if is_required(field):
        return {"level": "required", "hidden": False, "source": "schema-required", "hidden_source": None}
    entry = ((overrides or {}).get(entity) or {}).get(field.get("field_name")) or {}
    level, source = None, "default"
    if entry.get("level"):
        level, source = entry["level"], "file"
    elif field.get("field_level") in LEVELS:
        level, source = field["field_level"], "schema"
    hidden, hidden_source = False, None
    if entry.get("hidden") is not None:
        hidden, hidden_source = entry["hidden"], "file"
    elif field.get("field_hidden") is True:
        hidden, hidden_source = True, "schema"
    return {"level": level or DEFAULT_LEVEL, "hidden": hidden, "source": source, "hidden_source": hidden_source}
