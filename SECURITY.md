# Security policy

## Supported versions

Security fixes are made only on the latest release. The extension is in development (0.x) and has not received a formal
security audit.

## What the extension does and does not protect

The extension only changes which fields the dataset form shows. It adds no actions, no API endpoints and no stored data,
and it does not change validation, permissions, the dataset page, the API or any export. **Hiding a field is not access
control:** a hidden field's value is still submitted with the form, saved, shown on the dataset page and exported. Do
not hide a field to keep its value from anyone.

The levels file named in `ckanext.requirement_levels.file` is read from the server's disk; only the server's operator
can set it.

## Reporting a vulnerability

Do not open a public issue for a suspected vulnerability. Use GitHub's **Report a vulnerability** function in the
repository's Security tab. The maintainer will acknowledge the report, assess impact and coordinate a fix and disclosure.
If private vulnerability reporting is temporarily unavailable, open a public issue containing no sensitive detail and ask
the maintainer for a private contact channel.

Do not include live credentials, API keys, personal data or data copied from a production CKAN installation in a report.
