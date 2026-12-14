# Changelog

## [0.1.0] - 2026-12-14

First release.

- The dataset form shows required and recommended fields, with a button for the optional ones.
- A field can be hidden in the form. The form still submits its value.
- Levels come from the schema (`field_level`, `field_hidden`) or a levels file (`ckanext.requirement_levels.file`).
- `ckan requirement-levels list`.
- Swedish catalogues.
- `examples/dcat_ap_full.yaml`: levels for ckanext-dcat's `dcat_ap_full` from the obligations of DCAT-AP 3.0 (Dataset).
- The package declares the ckanext namespace, so it installs and loads on CKAN 2.11.1.
- Tested on CKAN 2.10, 2.11.1, the latest 2.11 and 2.12.
