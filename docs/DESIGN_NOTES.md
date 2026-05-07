# Design Notes

## The Boundary

This project separates deterministic checks from judgment-heavy work.

Use a helper when the task is mostly:

- file existence
- count comparison
- text search
- format validation
- template rendering
- local linting

Keep the work in agent instructions when the task requires:

- classifying ambiguous evidence
- deciding whether a record is active or historical
- writing user-facing language
- updating live systems
- using authenticated connectors

## Read-Only First

Most helpers are read-only. They should report evidence and exit cleanly. Mutation belongs only in helpers whose name makes the write obvious, such as `scaffold_record.py`.

## Config Over Regex Guessing

The helpers avoid trying to infer every meaningful number or destination from prose. Counts and search destinations live in JSON config files. That keeps false positives low and makes the operating contract explicit.

## Why Python

The helpers use Python 3.10+ and only the standard library. That keeps them portable across Windows, Linux sandboxes, and scheduled task runtimes without maintaining separate shell scripts.

## What Not To Automate

Do not wrap authenticated systems, external APIs, CRM state, email, calendars, or document stores with local scripts unless the script is only preparing local evidence. Those systems need proper connectors, permissions, auditability, and live-state handling.
