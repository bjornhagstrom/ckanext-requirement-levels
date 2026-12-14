# Contributing

Thank you for helping improve ckanext-requirement-levels. The extension is in development (0.x), so bug reports,
compatibility results (CKAN and ckanext-scheming versions, the schema used) and levels files for other schemas are
especially useful.

## Before opening an issue

- search existing issues;
- include the CKAN, ckanext-scheming and Python versions, and the plugin order in `ckan.plugins`;
- describe the expected and actual result;
- include reproducible steps and relevant logs with credentials and personal data removed.

Use a private security report instead of a public issue for vulnerabilities; see [SECURITY.md](SECURITY.md).

## Pull requests

1. Keep each pull request focused.
2. Add or update tests when changing behavior. Run the suite as the README's "Tests" section shows; continuous
   integration runs it on the newest CKAN 2.10, 2.11.1, the newest 2.11 patch and 2.12.
3. Update the README and changelog when user-visible behavior changes.
4. Internationalize all new user-visible strings: wrap them in `_(...)` with English source text, then add the Swedish
   text to `make_catalogues.py` and run it, as the README's "Translations" section shows. The tests fail when an
   extracted string has no translation or a `.mo` does not match its `.po`.
5. Disclose material generative-AI assistance in the pull request description (see [AI_ASSISTANCE.md](AI_ASSISTANCE.md)).

## Translations and levels files

A new language is welcome as a pull request: add `ckanext/requirement_levels/i18n/<locale>/LC_MESSAGES/ckanext-requirement-levels.po`
and its compiled `.mo`. A levels file for another well-known schema is welcome in `examples/`, with the source of its
levels in a comment at the top, as `examples/dcat_ap_full.yaml` has.
