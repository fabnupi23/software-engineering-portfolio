# Changelog

## [1.1.0] - 2026-12-13

### Added

- Link to VECTOR SPACE AI LAB, a separate independent research initiative, and to its
  first project (vector-space-data-engineering), under "Related work". Research projects
  are not part of `portfolio.json` and are not checked by the verifier.

## [1.0.0] - 2026-12-11

### Added

- Portfolio index (`README.md`) for the twelve published projects, grouped by category,
  with a skills-to-projects table.
- `portfolio.json`, the list of projects used by the verifier.
- `scripts/verify_portfolio.py`. It checks through the GitHub API that each project's
  repository is public, active, MIT-licensed, has a README, and that CI is green on its
  default branch. It also checks that every index document links every project.
- Unit tests for the verifier, and a workflow that runs it on push, weekly and on demand.
