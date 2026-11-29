# Repository Guidelines

## Project Structure & Module Organization

Each reusable skill lives in `skills/<skill-name>/`. A skill must provide a
`SKILL.md`; deterministic orchestration belongs in `scripts/`, and optional
agent-facing metadata belongs in `agents/`. Keep the three Gitea skills
independently installable.

Python unit tests live under `tests/test_*.py` (script behavior in
`tests/test_gitea_scripts.py`, layout checks in `tests/test_skill_layout.py`,
Release Please checks in `tests/test_release_please.py`, and benchmark checks
in `tests/test_benchmark_verification.py`). The isolated, Docker-backed Gitea
scenario is `tests/integration/run.sh`; benchmark fixtures live under
`tests/benchmark/`. Repository policy and user documentation are in the root
Markdown files and `.github/`.

## Build, Test, and Development Commands

This repository has no build step. Use Python 3.11 or newer.

```bash
scripts/check.sh
```

Checks Python formatting and lint, Bash formatting and static errors, and
Python syntax. Install the tools listed in `CONTRIBUTING.md` first.

```bash
python -m unittest discover -s tests -v
```

Runs the complete unit suite used by CI.

```bash
tests/integration/run.sh
```

Starts a temporary local Gitea container and exercises a real merge. It
requires Docker, Git, curl, jq, and Tea 0.14.0; never point it at a production
instance.

## Coding Style & Naming Conventions

Follow `.editorconfig`: UTF-8, LF endings, a final newline, and no trailing
whitespace. Indent Python with four spaces; Bash, Markdown, and YAML with two.
Target Python 3.11+, prefer the standard library, type annotations, `Path`, and
clear domain-specific exceptions. Shell scripts must use Bash strict mode
(`set -euo pipefail`). Use lowercase kebab-case for skill directories and
snake_case for Python functions and tests. Ruff formats and lints Python;
shfmt and ShellCheck validate Bash.

## Testing Guidelines

Tests use the standard-library `unittest` framework. Name files `test_*.py`,
classes `*Tests`, and methods `test_<behavior>`. Add focused regression tests
for behavior changes and integration coverage for Gitea API or merge flows.
There is no stated coverage threshold; meaningful boundary and failure-path
coverage is expected.

## Commit, Issue & Pull Request Guidelines

- Track each authorized feature or defect fix under one primary GitHub issue
  with scope and acceptance criteria limited to code/docs and automated
  tests/CI (never bind private deployment or operations verification to a
  public issue). Reuse that issue through implementation, CI, and merge.
- Use Conventional Commits with short imperative summaries (including the final
  squash-merge PR title) because Release Please derives versions and changelogs
  from commit history on `main` (for example `fix(merge): reject a changed PR
  head`, `feat(release): add tag prefix option`, or `!`/`BREAKING CHANGE` for
  breaking changes).
- Keep pull requests focused, link the tracking issue with `Closes #<number>`
  so merging closes it automatically, list validation results, and add tests
  for behavior changes. Update both `README.md` and `README.zh-CN.md` when
  public usage changes. Complete the PR checklist and exclude credentials,
  private URLs, personal data, caches, and absolute local paths.
- After merge or handoff, remove unneeded temporary worktrees and merged local
  task branches (after confirming no unmerged unique commits remain), and prune
  stale remote-tracking references safely (`git remote prune origin --dry-run`
  first).

## CI, Release & Security Hygiene

- Pin every external GitHub Action in `.github/workflows/` to a reviewed full
  40-character commit SHA with a version comment, use `ubuntu-24.04` runners,
  set `persist-credentials: false` on `actions/checkout`, and grant minimal
  job-level `permissions`.
- Do not upload downloadable Actions artifacts from CI or release workflows.
  Keep `DOCKER_BUILD_RECORD_UPLOAD=false` when Docker runs in CI.
- Release strictly through the Release Please workflow documented in
  `RELEASING.md`; never manually bump versions, overwrite published releases,
  or move published tags. Distinguish workflow edits, passing CI, and a
  published release in reports.
- Never embed Gitea credentials or installation-specific assumptions. Keep
  credentials in Tea's local store, use explicit inputs, fail safely, and
  follow `SECURITY.md` for private vulnerability reports.
