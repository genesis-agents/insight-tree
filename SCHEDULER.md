# Cloud-only scheduler: atomic admission and public progress

The sole intended scheduled entrance (currently paused) is 通信洞察树统一调度. It runs in ChatGPT's cloud
at 07:00/10:00/13:00/16:00 America/Toronto. No task reads ChatGPT conversation history or automation run history to determine its state. The other two logical roles retain
their original duties but are not independently scheduled. No local device or
credential is required. Only public technical state belongs on GitHub.

## Deployment and activation
1. Reconnect GitHub with access limited to genesis-agents/insight-tree. Fetch
   actual main, compare the template changes against that exact baseline.
2. Create a protected-main PR for scripts/pipeline/scheduler_state.py, its tests,
   the template, source regression tests, and regenerated tree.html. Run the
   complete existing quality gate and the new scheduler test. Do not change
   or bypass branch protection. Confirm actual Pages deployment.
3. Initialize isolated control/insight-scheduler with one scheduler-state.json
   using scheduler_state.initial(as_of=actual frozen campaign date), then set halted=true and halt_reason=deployment_hold. Create an
   isolated tree and commit, never merge this state branch to main. Do not copy
   existing source samples into completed per-domain coverage. Reconcile Issue
   #129 and real main audit history before marking any unit.
4. Update the single cloud automation to require atomic admission below.
   Keep its present schedule and both other entrances paused. Verify saved
   configuration and exercise only a dry-run race test; no actual source scan
   merely to validate deployment.

## Atomic transport using GitHub connector
A local calculation or a GitHub issue comment is NOT an atomic mutex.
Use the shared Git ref control/insight-scheduler, never main.
- Count every external request (including these steps and all search subqueries);
  one active external call, 5-second gap, at most 20 per slot and 4 slots/day.
- Read ref head H and state from exactly H. If any prior run may still be live,
  state is unknown, not a configured slot, budget is exhausted or cooldown is
  in force, stop without research. Do NOT auto-expire a lease.
- Generate next state using the verified main scripts/pipeline/scheduler_state.py reserve() (run owner + Toronto slot + role). Never reconstruct an unverified state by model inference. Run only deterministic transition logic in cloud scratch; do not rely on a user computer.
- Create tree from H's tree with only scheduler-state.json updated; create a
  commit whose sole parent is H. Atomically fast-forward control/insight-scheduler
  to that commit using update_ref(force=false, expected_sha=H). Different
  sibling commits cannot both fast-forward from H. A rejected lease means stop,
  not retry. Proceed only once actual success is returned.
- For every subsequent state transition, verify the current owner and exact
  ref, compute progress()/close(), use same compare-and-swap. A stale owner
  cannot update with an old head. Reuse the newly returned head and tree only
  after confirmed successful commit. If another writer advances the ref,
  stop instead of overwriting. Ensure every commit includes its own transport
  costs in the reported count before sending; reserve enough calls to close.
- No request after any 429, even to report it remotely. Save local cloud
  automation result for the user, including actual count, cursor, 429 state and Retry-After.
  The already persisted lease stays occupied. A later slot must NOT read that run result,
  task history, conversation history, other task prompts, or ChatGPT conversation APIs.
  No automatic recovery from an orphaned lease. Explicit user authorization and independent
  verification of termination are required before an operator reconciles via
  close(previous_terminated=True). If uncertain, halt; do not silently reclaim.
  At most 3 successive failures before halt.
  A safe cooldown and next ordinary slot are both required before recovery.
- A lease is a *cooperative admission gate*. Git's ref CAS enforces mutual
  exclusion of admitted agents, not the ChatGPT account-wide model/tool quota.
  The automation cannot intercept other conversations or tools; no absolute
  429 guarantee. The 20-call individual cap remains a cooperative budget
  unless every external call is routed through an independently enforcing
  dispatcher.

## Progress semantics
Each actual audit yields per-domain unit records keyed domain|window; 0 means
explicit planned source traversal, 30/90/365 historical campaign with frozen
start/end dates. Complete requires exhaustive enumeration of the accessible
declared source scope and a real published audit. Search results, one sample,
identity check, blocked/inaccessible archives, and partial pagination are
never complete. A full 365-day enumeration may certify aligned smaller
windows only if their own date boundaries are evidenced. New source domains
enter denominator immediately. No fabricated historical coverage.

UI reads the exact public control branch state via one GET (no credentials),
shows each window, latest lease, budget, role, cursor, cooldown and all
checkpointed rounds in a paginated view. While user views it and a valid
lease is active, no more than 3 additional state reads, one per 3 minutes;
no other background polling or Agent triggers. 403/429 stops reads.
An active lease with expired deadline shows unconfirmed rather than claiming
that work ended. This UI is checkpoint-based, not a per-request telemetry stream.

Existing main discovery audits, evidence, entities, quality checks, and tree
are authoritative. The branch contains no account identifiers, personal data,
credentials, unpublished proprietary material, or private prompts.


## Explicit one-time manual trial (operator authorized, no retry)

A manually authorized trial outside 07:00/10:00/13:00/16:00 is admitted only
when the shared control state has a `trial` object with `kind: manual`,
`status: armed`, an exact Toronto local `allowed_slot` (YYYY-MM-DDTHH:MM),
`auto_retry: false`, and a unique public non-secret `authorization` of the
form manual-<8+ lowercase letters/digits/hyphens>. An ordinary trial is also
restricted to its exact armed slot. No fake timestamp, no retroactive slot,
no alternate slot. The existing ±15-minute admission window, one-owner
atomic CAS, 20-unit reservation, daily 80-unit budget, deadline, and no
automatic orphan recovery all remain in force. Replace any prior unrun
trial only with explicit operator approval, confirmed no active lease, and
a fast-forward state commit. Do not independently schedule a second run.

The canonical reserve transition consumes the armed trial, sets
`in_progress` and its owner; canonical close automatically re-locks the
ledger and marks `awaiting_review`, even for a normal outcome. An error
before successful close preserves the lease and blocks later work. If 429
occurs, stop immediately without an external closure write or any retry.
Explicit review is required before further activation. Manual authorization
is not a bypass of GitHub authentication, the daily budget, or ChatGPT
account limits.
