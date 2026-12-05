---
name: gitea-review
description: Review or re-review Gitea pull requests from `/review` commands or Gitea `/pulls/NUMBER` URLs, using Tea/Gitea API only, then submit and verify a formal review. Isolate each PR in one reusable sub-agent and select an available model by capability tier.
---

# Review Gitea PR

Use `scripts/review_pr.py` and the Tea/Gitea API. Keep code judgment with one
dedicated PR worker and work directly from the bounded patches.

## Route once at the parent

Keep parent commentary to one routing notice and the final result. Use only
the classification response at the parent.

1. Derive a stable worker name such as `review_owner_repository_123`.
2. Run exactly one routing request:

   ```bash
   <skill-dir>/scripts/review_pr.py classify <PR_URL>
   ```

   Read only `login`, `pr.head`, `stats`, and `review_profile`.
3. Select the worker model from `review_profile.worker.capability_tier`.
4. For a new PR, spawn exactly one worker with no inherited conversation and
   the marker `PR_REVIEW_WORKER`. Pass only the PR URL, selected Tea login when
   applicable, classified head/lane/tier, runtime model selection, and the
   user's review requirement.
5. Wait once and return the worker result without duplicating its analysis.
   Reuse the same worker for later reviews of this PR. If it is unavailable,
   create one replacement and reconstruct only this PR from Gitea.

If sub-agents are unavailable, disclose that isolation is unavailable and run
worker mode locally. When the prompt contains `PR_REVIEW_WORKER`, skip routing
and delegation and execute the worker workflow below.

Choose from the current runtime's available models and reasoning options,
respecting user choice, budget, and latency. Use a reliable bounded reviewer for
`standard`, strong cross-file reasoning for `advanced`, and the strongest
available reviewer for `highest`. Inherit the current model when it meets the
tier or when the catalog is unavailable. Disclose any unverified or unmet tier.
Pass the selection to the worker and reassess it on reuse. If the worker cannot
make a required model change, reconstruct the PR in one replacement worker.

## Prepare once at the worker

Run exactly once:

```bash
<skill-dir>/scripts/review_pr.py prepare <PR_URL>
```

Use `--login <profile>` only when the user selects a profile or when the script
reports ambiguous access. Keep credentials in Tea's store.

The script always accesses Gitea. In a managed sandbox, request network
escalation on the first invocation and run the executable directly. If an
escalated call reports `network_access_required`, report it without changing
profiles or claiming credentials expired.

Use the returned `snapshot`, `instructions`, and `initial_patch` for the
first pass.

- `focused-rereview`: reassess only the previous finding or clarification.
- `fast`: when `initial_patch_limited` is true, fetch all omitted files in
  the supplemental batch before approving.
- `medium`/`large`: start with the supplied high-risk patches and inventory.

Allow at most one supplemental batch using one `show --files ...` command or
one batched Tea API request. Stop when each candidate blocker is reproduced or
disproved. Ignore CI unless explicitly requested; do not expand into unrelated
code merely to find an issue.

## Submit once

Use `request-changes` for a reproducible P0/P1 blocker, `approve` when none
remains, and `comment` only when requested. Do not block on style, optional
refactoring, or accepted/deferred behavior.

Submit concise multiline Markdown exactly once:

```bash
<skill-dir>/scripts/review_pr.py submit <PR_URL> \
  --expected-head <HEAD_SHA> \
  --state approve|request-changes|comment \
  --body '<MULTILINE_MARKDOWN>'
```

Verify reviewer, state, head, and line breaks using `latest_review` from the
submission. Return the outcome, actionable findings or confirmed fixes,
reviewed head, and review link.
