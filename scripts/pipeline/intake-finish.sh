#!/usr/bin/env bash
# Server-side completion of a trusted intake proposal, started when the required
# push-triggered quality run on an intake branch finishes. The Agent's last action
# is the push that starts that run; merge, lease release, Pages and issue closure
# happen here. Nothing is bypassed: GitHub still enforces the required check at merge.
#   quality passed on the PR head + lane paths unchanged on main -> merge, release, close
#   main changed this lane's paths since admission               -> close stale PR, release, regenerate
#   anything else                                         -> do nothing (PR and lease stay for review)
set -euo pipefail
repo=$GITHUB_REPOSITORY
[[ "$RUN_EVENT" == push && "$RUN_CONCLUSION" == success ]] || { echo "Not a passed push quality run"; exit 0; }
# Server-generated proposals only: evidence intake and Agent publish uploads.
[[ "$RUN_BRANCH" =~ ^(intake/issue|synthesis/issue|trends/issue|discovery/run-issue)-([1-9][0-9]*)-[0-9]+-[0-9]+$ ]] || { echo "Not a server proposal branch"; exit 0; }
issue=${BASH_REMATCH[2]}
branch=$RUN_BRANCH

pr_json=$(gh pr list --repo "$repo" --state open --head "$branch" --json number,headRefOid,baseRefName,author -q '.[0] // empty')
[[ -n "$pr_json" ]] || { echo "No open PR for $branch"; exit 0; }
pr=$(jq -r .number <<<"$pr_json")
head=$(jq -r .headRefOid <<<"$pr_json")
[[ "$(jq -r .baseRefName <<<"$pr_json")" == main ]] || { echo "PR does not target main"; exit 0; }
# The passed run must be for the PR head exactly; a newer push gets its own run.
[[ "$head" == "$RUN_SHA" ]] || { echo "Run is not for the current PR head"; exit 0; }

git config user.name 'github-actions[bot]'
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
git fetch -q --no-tags origin main
lease=$(python3 scripts/pipeline/write_lease.py show --ref "$branch")
owner=$(jq -r '.owner // empty' <<<"$lease")
[[ "$(jq -r '.branch // empty' <<<"$lease")" == "$branch" && "$owner" == actions-* ]] || { echo "Branch does not hold its lane's server lease"; exit 0; }
base=$(jq -r .base_sha <<<"$lease")
live=$(git rev-parse origin/main)
release() { python3 scripts/pipeline/write_lease.py release --owner "$owner" --ref "$branch" --pr "$pr"; }
git fetch -q --no-tags origin "$head"

# Other lanes may merge in between (disjoint paths); only a change to this lane's own
# paths since admission makes the proposal stale.
if ! why=$(python3 scripts/pipeline/write_lease.py check --ref "$branch" --head "$head" 2>&1); then
  gh pr close "$pr" --repo "$repo" --comment "Server finish: ${why#Write gate held: } (base ${base:0:7}, main ${live:0:7}); stale proposal closed, lease released, regenerating from latest main." >/dev/null
  release
  # workflow_dispatch is the event GITHUB_TOKEN may start; the upload is re-validated on the new main.
  gh workflow run agent-intake.yml --repo "$repo" -f issue="$issue"
  exit 0
fi

# Parallel evidence: other Agents' leaves may have merged since admission. Validate the
# exact merge result (same scripts quality runs) so a concurrently ingested duplicate
# event is caught here instead of landing twice.
if [[ "$live" != "$base" && "$branch" == intake/* ]]; then
  git checkout -q --detach origin/main
  if ! { git merge -q --no-ff --no-edit "$head" >/dev/null 2>&1 \
         && python3 scripts/core/rebuild.py >/dev/null && python3 scripts/core/dedup.py >/dev/null \
         && python3 scripts/tests/test_dedup.py >/dev/null 2>&1; }; then
    git merge --abort 2>/dev/null || true
    gh pr close "$pr" --repo "$repo" --comment "Server finish: evidence merged by another Agent since admission conflicts with this proposal (merge or hard dedup failed on main ${live:0:7}); closed, lease released, re-running intake on latest main." >/dev/null
    release
    gh workflow run agent-intake.yml --repo "$repo" -f issue="$issue"
    exit 0
  fi
  echo "Merged-result dedup passed on main ${live:0:7}"
fi

gh pr merge "$pr" --repo "$repo" --merge --match-head-commit "$head"
release
merge=$(gh pr view "$pr" --repo "$repo" --json mergeCommit -q .mergeCommit.oid)
# A merge made with GITHUB_TOKEN does not start push workflows; publish the site explicitly
# (workflow_dispatch is allowed; pages.yml also runs hourly as a fallback).
gh workflow run pages.yml --repo "$repo" --ref main || echo "Pages dispatch failed; the hourly run will publish."
msg="Server finish: required quality passed on ${head:0:7}; merged as ${merge:0:7}; lease released."
# Records the intake held for review stay in the queue: the issue remains open and is
# labelled held-review until an Agent re-submits or closes them with a reason.
receipt=$(gh issue view "$issue" --repo "$repo" --json comments -q '[.comments[].body|select(startswith("## Agent intake receipt"))]|last // ""')
if grep -qE '\*\*held_[a-z_]+\*\*' <<<"$receipt"; then
  gh label create held-review --repo "$repo" --color FBCA04 --description "挂起待审的上传记录" 2>/dev/null || true
  gh issue edit "$issue" --repo "$repo" --add-label held-review >/dev/null
  gh issue comment "$issue" --repo "$repo" --body "$msg Accepted records are on main; held records above remain open for review (label held-review)." >/dev/null
else
  gh issue close "$issue" --repo "$repo" --reason completed --comment "$msg" >/dev/null
fi
echo "Merged PR $pr as $merge"
