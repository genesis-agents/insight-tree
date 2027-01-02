#!/usr/bin/env bash
set -euo pipefail
[[ "$ISSUE_NUMBER" =~ ^[1-9][0-9]*$ ]]
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
gh api "repos/$GITHUB_REPOSITORY/issues/$ISSUE_NUMBER" > "$work/issue.json"
jq -e '.state=="open" and (.title|startswith("[Agent Upload] entity-review ")) and any(.labels[]; .name=="agent-upload") and (has("pull_request")|not)' "$work/issue.json" >/dev/null
prefix="entity/issue-$ISSUE_NUMBER-"
existing=$(gh pr list --repo "$GITHUB_REPOSITORY" --state open --limit 100 --json headRefName,url | jq -r --arg prefix "$prefix" '.[] | select(.headRefName|startswith($prefix)) | .url' | head -n1)
if [[ -n "$existing" ]]; then echo "An entity PR is already open: $existing"; exit 0; fi
git fetch origin main --quiet
git checkout --detach origin/main
base=$(git rev-parse HEAD)
# Derived views are not committed; generate main's snapshot for the checks below.
python3 scripts/core/rebuild.py
jq -r '.body // ""' "$work/issue.json" > "$work/submission.json"
python3 scripts/tests/test_entity_review.py
if ! python3 scripts/pipeline/entity_review.py --input "$work/submission.json" --issue "$ISSUE_NUMBER" --base-sha "$base" --receipt "$work/receipt.json" --apply; then
  gh issue comment "$ISSUE_NUMBER" --repo "$GITHUB_REPOSITORY" --body "Entity review rejected. Read workflow logs and correct the issue; no dictionary entry was published."
  exit 1
fi
count=$(jq -r '.accepted_count' "$work/receipt.json")
jq -r '"## Autonomous entity review receipt\n\nBase: "+.base_sha+"\nAccepted candidates: "+(.accepted_count|tostring)+"\n\n"+([.results[]|"- "+.name+": "+.decision+" — "+.reason+"; near IDs: "+(.near_ids|join(", "))]|join("\n"))' "$work/receipt.json" > "$work/comment.md"
if [[ "$count" == 0 ]]; then
  gh issue comment "$ISSUE_NUMBER" --repo "$GITHUB_REPOSITORY" --body-file "$work/comment.md"
  if jq -e 'all(.results[]; .decision=="skipped_existing")' "$work/receipt.json" >/dev/null; then gh issue close "$ISSUE_NUMBER" --repo "$GITHUB_REPOSITORY" --reason completed; fi
  exit 0
fi
python3 scripts/core/rebuild.py
python3 scripts/core/dedup.py
branch="$prefix$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"
git config user.name 'github-actions[bot]'
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
# Claim the sole main writer after a nonempty candidate set is validated,
# before creating/pushing the proposal. Busy or stale admission stops here.
python3 scripts/pipeline/write_lease.py acquire --owner "actions-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT" --ref "$branch" --base "$base"
git checkout -b "$branch"
git add entities.json "proposals/entity-issue-$ISSUE_NUMBER.json"
git commit -m "entity: issue #$ISSUE_NUMBER source-backed canonical candidates"
python3 scripts/pipeline/entity_review.py --guard
git push origin "HEAD:refs/heads/$branch"
printf '\n\nRefs #%s. Independent source review by Agent required before protected merge.\n' "$ISSUE_NUMBER" >> "$work/comment.md"
pr=$(gh pr create --repo "$GITHUB_REPOSITORY" --base main --head "$branch" --title "Entity intake #$ISSUE_NUMBER: $count canonical candidate(s)" --body-file "$work/comment.md")
printf '\nProtected pull request: %s\n' "$pr" >> "$work/comment.md"
gh issue comment "$ISSUE_NUMBER" --repo "$GITHUB_REPOSITORY" --body-file "$work/comment.md"
gh workflow run quality.yml --repo "$GITHUB_REPOSITORY" --ref "$branch"
