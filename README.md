# ckanext-requirement-levels

Shows the fields of a [ckanext-scheming](https://github.com/ckan/ckanext-scheming) dataset form by **requirement level**:
*required*, *recommended* or *optional*. Three buttons above the form show or hide the recommended and optional
fields, so an editor starts with the fields that matter and opens the rest when needed. A field can also be
**hidden** in the form.

The level only changes what the editor sees in the form. It does not change validation, the dataset page, the API
or any export. Hiding a field is not access control: the value is still saved, shown on the dataset page and
exported.

**Status:** version 0.1.0, alpha. Tested on CKAN 2.10, 2.11.1, the latest 2.11 and 2.12, with ckanext-scheming.

## Install

```sh
pip install ckanext-requirement-levels
```

```ini
ckan.plugins = ... requirement_levels scheming_datasets ...
```

List `requirement_levels` **before** `scheming_datasets`: CKAN reads the template folders of the plugins in the order
they are listed, and the first one wins. The extension overrides the block `basic_fields` of scheming's
`scheming/package/snippets/package_form.html` and extends whichever template comes next (written against
scheming 3.1.0). A plugin listed before `requirement_levels` that has its own `package_form.html` takes precedence, and
the levels are then not shown. A plugin listed after it that defines its own `basic_fields` block loses that block,
because this one does not call `super()`.

## Setting a level

A field has a level from one of three places. The first that applies wins:

1. **The schema requires it** (`required: true`, or the validator `not_empty`): the field is always *required*
   and can never be hidden, because the form could not be saved without it. The validator `scheming_required`
   does not count: it is `not_empty` only when `required` is set, and the presets `select`, `radio` and `date`
   use it for optional fields.
2. **The levels file**, named in `ckanext.requirement_levels.file`:

   ```yaml
   dataset:
     title: required
     notes: required
     spatial_coverage: optional
     provenance: {level: optional, hidden: true}
     access_rights: {hidden: true}
   ```

   An entry is a level, or a mapping with `level` and/or `hidden`. The key `dataset` applies to every dataset type
   that scheming handles. A mistake in the file stops CKAN at start with a message that says where. The file is
   read again when it changes, so an edit needs no restart; a mistake made while CKAN runs is logged and the last
   good version stays in use.
3. **The schema**, with the keys `field_level` (`required`, `recommended` or `optional`) and `field_hidden: true`
   on a field.

A field with none of these is *recommended*. A schema that you do not control, such as the schemas of
ckanext-dcat, is classified through the levels file; your own schema can carry the keys.

`examples/dcat_ap_full.yaml` is a levels file for the schema `dcat_ap_full` of ckanext-dcat 2.4.4, with the
obligations of DCAT-AP 3.0 for the class Dataset (mandatory, recommended, optional). Copy it and change it for your own
needs.

## What the editor sees

- The required and recommended fields are shown, the optional ones are folded away behind the *Optional* button.
- A field that already has a value, or an error, is always shown, so nothing is hidden behind a button.
- Without JavaScript every field is shown and the buttons are not.
- A hidden field is not shown, unless it has an error: the editor must be able to fix it.
- Nothing is remembered between page loads.

## Why a hidden field stays in the form

The field is still in the page, inside a `hidden` element, so the browser submits its value. A field that the form
leaves out is cleared on the next save, because `package_update` replaces the whole dataset (the open
ckanext-scheming pull request #243 describes the same loss). A field hidden this way keeps its value, and the
value can still be changed through the API.

## Command line

```sh
ckan requirement-levels list
```

Lists every dataset field with its level, whether it is hidden and where that comes from, and warns about a field
the file names that the schema does not have, a `field_level` that is not a level, and a file entry that the
schema's own `required` overrides.

## Configuration

| Setting | Default | Meaning |
|---|---|---|
| `ckanext.requirement_levels.file` | empty | Path to the levels file |

## Language

Source texts are English. Swedish catalogues are included (`sv`, `sv_SE`).

## Translations

Extract the texts with `PYTHONPATH=. python -m babel.messages.frontend extract -F babel.cfg -o ckanext/requirement_levels/i18n/ckanext-requirement-levels.pot .`,
add the Swedish text to `make_catalogues.py` and run `python make_catalogues.py`, which writes and compiles `sv` and `sv_SE`.

## Not covered

- The resource form has no levels.
- Group and organization forms have no levels.
- Fields that another extension draws outside the scheming field loop are not wrapped, so they are always shown.
- There is no admin page to change levels at run time. The pull request
  [ckanext-scheming #460](https://github.com/ckan/ckanext-scheming/pull/460) (database schemas with an admin
  editor) would let an admin set `field_level` on a field; this extension reads that key.

## Tests

The tests pass on CKAN 2.10, 2.11.1, the latest 2.11 and 2.12. The simplest way to run them is the isolated Docker
stack that CI uses (CKAN with ckanext-scheming, PostgreSQL, Solr and Redis; nothing else is touched):

```sh
docker compose -f docker-compose.test.yml up --build --abort-on-container-exit --exit-code-from tests
CKAN_VERSION=2.10 SOLR_VERSION=2.10 docker compose -f docker-compose.test.yml up --build --abort-on-container-exit --exit-code-from tests
python3 bin/check-ckan-imports
```

The default is CKAN 2.12; set `CKAN_VERSION` and `SOLR_VERSION` for another release line (for 2.11.1, `SOLR_VERSION=2.11`).

Without Docker, the tests that need no database:

```sh
pytest ckanext/requirement_levels/tests/test_levels.py ckanext/requirement_levels/tests/test_i18n.py
```

The form tests need CKAN's test database: `pytest --ckan-ini=test.ini -m integration`.

## License

MIT. See [LICENSE](LICENSE). AI assistance is disclosed in [AI_ASSISTANCE.md](AI_ASSISTANCE.md). Contributions: see
[CONTRIBUTING.md](CONTRIBUTING.md); security reports: see [SECURITY.md](SECURITY.md).
