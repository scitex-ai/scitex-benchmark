# Changelog

All notable changes to `scitex-benchmark` are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- A pushed `v*` tag whose commit is on `main` and whose version matches
  `pyproject.toml` now runs the tests, builds, publishes to PyPI (trusted
  publishing) and creates the GitHub release, with no manual dispatch.
  `workflow_dispatch` stays optional: from `main` with `publish=true` it
  re-runs publication of an existing tag; with `publish=false` it qualifies a
  branch without publishing.

## [0.1.6] - 2026-12-09

- Preserve user-requested benchmark and profiler reports on stdout using the SciTeX plain console.
- Declare the SciTeX Logging dependency required by the reporting code.
- Qualify the reviewed source and distribution artifacts before explicitly publishing from main.

## [0.1.3]

- Initial CHANGELOG entry — see git log for prior history.
