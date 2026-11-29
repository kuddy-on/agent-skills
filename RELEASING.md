# Releasing Agent Skills

Releases are published exclusively from protected `main` through
[Release Please](https://github.com/googleapis/release-please) and GitHub
Actions. Never bump versions manually, overwrite a published release, or move a
published tag.

## Versioning policy

- Use Conventional Commits on `main`, including the final squash-merge PR title
  (`fix:`, `feat:`, or `!` / `BREAKING CHANGE`).
- `release-please-config.json` uses the `simple` release type with
  `initial-version: "0.1.0"`, `include-v-in-tag: true`, `draft: true`, and
  `bump-minor-pre-major: true` (keeping pre-1.0 breaking changes on `0.x` minor
  increments until `1.0.0` is intentionally released).
- `.release-please-manifest.json` and `version.txt` are updated together by
  Release Please alongside `CHANGELOG.md`.

## Release workflow

`.github/workflows/release-please.yml` runs on pushes to `main` (and manual
`workflow_dispatch`) in three minimal-permission jobs:

1. **`prepare`** (`GITHUB_TOKEN`): waits for the exact-head push CI run
   (`.github/workflows/test.yml`) on `main` to succeed, confirms `GITHUB_SHA`
   still matches `refs/heads/main`, and invokes Release Please with
   `skip-github-pull-request: true` to create a **draft** GitHub Release if a
   release PR was just merged.
2. **`publish`** (`GITHUB_TOKEN`): runs only when `prepare` creates a draft
   release. It checks out `release_sha`, verifies `HEAD`, `version.txt`,
   `.release-please-manifest.json`, and `v<version>` match, and flips the draft
   release to published (`--draft=false`). If any check fails, the release stays
   in draft state.
3. **`release-pr`**: runs after `prepare` (and `publish`, if triggered) to
   create or update the next release pull request (`skip-github-release: true`).

CI and release workflows do not upload downloadable Actions artifacts.

## Release pull request CI automation (optional GitHub App)

By default, when no Release GitHub App is configured, `release-pr` falls back to
the job-scoped `GITHUB_TOKEN`:

- Repository Actions settings must allow GitHub Actions to create pull requests
  (`can_approve_pull_request_reviews: true`).
- Because PRs created with `GITHUB_TOKEN` do not trigger `pull_request`
  workflows automatically, a maintainer must update the release PR branch (or
  trigger required checks) before merging.

To trigger `pull_request` CI, Dependency Review, and CodeQL automatically on
release PRs without using a personal PAT:

1. Create and install a minimal-permission GitHub App on this repository with
   only `Contents: Read and write`, `Pull requests: Read and write`, and
   `Metadata: Read-only`.
2. Configure repository Actions variable `RELEASE_APP_CLIENT_ID` and Actions
   secret `RELEASE_APP_PRIVATE_KEY` (delete any local `.pem` copy immediately
   after uploading).
3. Disable "Allow GitHub Actions to create and approve pull requests" in
   repository Actions settings once the App is active.

When `vars.RELEASE_APP_CLIENT_ID` is set, `release-pr` mints a short-lived
installation token via SHA-pinned `actions/create-github-app-token` and fails
closed if token minting fails. Actual tag/release publication always remains on
the built-in `GITHUB_TOKEN`.
