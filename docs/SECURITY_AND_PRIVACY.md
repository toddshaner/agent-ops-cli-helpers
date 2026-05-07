# Security and Privacy

This repository is designed to be safe as a public reference implementation.

## Included

- Generic helper scripts
- Fictional sample workspace files
- Example JSON configs
- Unit tests
- Architecture notes

## Not Included

- Private workspace files
- Customer or prospect data
- API keys or tokens
- Connector configuration
- Local machine paths
- Internal project names
- Authenticated-system exports

## Sanitization Rules

Before publishing a helper pattern like this, scan for:

- local absolute paths
- names of private companies or people
- email addresses
- API keys, tokens, and secrets
- references to live customer, prospect, or client records
- internal system names that should not be public

## Runtime Safety

The default helpers are read-only. `scaffold_record.py` writes files by design, but it preflights templates and collision checks before creating the target folder.
