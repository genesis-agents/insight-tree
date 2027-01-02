#!/usr/bin/env bash
# Server-side publishing of an Agent "publish" upload: synthesis report, trend bindings
# or discovery audit. The Agent only uploads the finished file(s) in an issue; the server
# writes them, runs the same guard quality uses, takes its lane's write lease and opens
# the protected PR. intake-finish.yml completes it after push quality.
set -euo pipefail
[[ "$ISSUE_NUMBER" =~ ^[1-9][0-9]*$ ]]
repo=$GITHUB_REPOSITORY
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
gh api "repos/$repo/issues/$ISSUE_NUMBER" > "$work/issue.json"
jq -e '.state=="open" and (.title|startswith("[Agent Upload] publish ")) and any(.labels[]; .name=="agent-upload") and (has("pull_request")|not)' "$work/issue.json" >/dev/null
for p in synthesis/issue trends/issue discovery/run-issue; do
  if gh pr list --repo "$repo" --state open --limit 100 --json headRefName -q '.[].headRefName' | grep -q "^$p-$ISSUE_NUMBER-"; then
    echo "A publish PR for this issue is already open"; exit 0
  fi
done
git fetch origin main --quiet
git checkout --detach origin/main
base=$(git rev-parse HEAD)
# Derived views are not committed; generate main's snapshot for the checks below.
python3 scripts/core/rebuild.py
jq -r '.body // ""' "$work/issue.json" > "$work/submission.json"
reject() { gh issue comment "$ISSUE_NUMBER" --repo "$repo" --body "$1" >/dev/null; exit 1; }
if ! kind=$(python3 scripts/pipeline/publish_submission.py "$work/submission.json" 2>"$work/err"); then
  reject "Publish rejected: $(tail -c 1500 "$work/err"). Nothing was written; fix the issue body, then remove and reapply agent-upload."
fi
case "$kind" in
  synthesis) branch="synthesis/issue-$ISSUE_NUMBER-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT" ;;
  trends)    branch="trends/issue-$ISSUE_NUMBER-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT" ;;
  discovery) branch="discovery/run-issue-$ISSUE_NUMBER-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT" ;;
esac
python3 scripts/core/rebuild.py
git config user.name 'github-actions[bot]'
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
git checkout -q -b "$branch"
git add -A synthesis trends discovery
git commit -q -m "$kind: publish issue #$ISSUE_NUMBER"
# Same guard the quality gate applies to this branch kind; a failure writes nothing.
export GITHUB_REF_NAME="$branch"
git update-ref refs/remotes/origin/main "$base"
case "$kind" in
  synthesis) guard=(python3 scripts/guards/synthesis_guard.py) ;;
  trends)    guard=(python3 scripts/guards/trend_work_guard.py) ;;
  discovery) guard=(python3 scripts/guards/discovery_guard.py --append-guard) ;;
esac
if ! "${guard[@]}" >"$work/guard.log" 2>&1; then
  reject "Publish rejected by the $kind guard: $(tail -c 1500 "$work/guard.log"). Nothing was written."
fi
python3 scripts/pipeline/write_lease.py acquire --owner "actions-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT" --ref "$branch" --base "$base"
git push -q origin "HEAD:refs/heads/$branch"
printf '## Publish receipt\n\nKind: %s\nBase: `%s`\nGuard: %s\n\nRefs #%s. Push a same-tree commit to start the required quality check; the server merges after it passes.\n' \
  "$kind" "$base" "$(tail -n 1 "$work/guard.log")" "$ISSUE_NUMBER" > "$work/comment.md"
pr=$(gh pr create --repo "$repo" --base main --head "$branch" --title "Publish #$ISSUE_NUMBER: $kind" --body-file "$work/comment.md")
printf '\nProtected pull request: %s\n' "$pr" >> "$work/comment.md"
gh issue comment "$ISSUE_NUMBER" --repo "$repo" --body-file "$work/comment.md" >/dev/null
gh workflow run quality.yml --repo "$repo" --ref "$branch"
