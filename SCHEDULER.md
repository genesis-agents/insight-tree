# Cloud-only scheduler: atomic admission and public progress

The sole intended scheduled entrance (live activation is determined only by the exact control state) is 通信洞察树统一调度. It runs in ChatGPT's cloud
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


## Balanced growth admission (required after deployment)

Exactly the existing scheduler CAS transport. The cloud entrance runs the latest
main `scheduler_state.reserve` with role discovery and
`growth_context={registry,radar,base_sha}` taken from ONE exact main SHA. It must
use the returned `lease.growth_plan` theme, domain, lane, audit_group, window_days, approved_sources
and excluded_work_ids. No separate schedule or quota. Since 2027-01-02 (operator decision) fresh discovery
runs twice daily in the morning/evening star-digest engine; all four turns here go to
the research layers first and discovery is the fallback when no layer has work. If slots are
missed or there is no actual discovery attempt, the system does not claim SLA
compliance or new evidence. In each completed discovery rotation every actual
theme is served once, independent of the number of existing leaves; newly added
themes enter automatically. Lowest evidence count breaks initial/same-time
ties, so security is the first unserved theme on today's snapshot. Within the chosen theme, its actual domains rotate independently by the same oldest-attempt rule. The lane
rotates open, industry, science (first three use a 7-day sample), historical (30/90/365 successively), market
(≤90d); source list suggestions are existing admitted domains, not restrictions
on independent open discovery. The audit_group is an existing formal radar group, not a new source admission. Security uses its own formal `security` audit group for every lane, including science and historical 30/90/365; pre-deployment snapshots may still use the legacy network/research fallback. Prior audit records remain unchanged. Existing full lane/indicator/expectation and
append-only audit gate rules are maintained across slots; a partial turn must
not be represented as a completed daily audit. An audit may need several slots.

Close with real `growth_receipt={theme,domain,lane,audit_group,window_days,status,query,opened_urls,
reason,work_ids,deferred}`. status is attempted (real original source accessed),
partial, blocked (actual attempted work, bounded scope), or not_attempted (no
query/URLs/work IDs/deferred; no fairness advancement). Work IDs are stable
candidate/relation identifiers, not a new count of evidence. For an actionable
blockage, include `deferred:[{id,reason,unblock_condition,evidence_id}]` with its
ID also in work_ids. No re-reading the same candidate merely because base/date
changed: excluded_work_ids is authoritative. Canonical planner migrates the
existing explicitly blocked-full-rebuild relation checkpoint only; it does not
infer historical discovery success. A real successful audit/knowledge write
still uses the separate existing protected writer lease and exact PR checks.
The gate checks structural integrity, not truthfulness of external query logs.

Deferred items stay durable until the concrete prerequisite changes. The
ordinary maintenance role (NOT an extra job or slot) is admitted only after
three actual discovery attempts since the last maintenance attempt and a
distinct independent prerequisite receipt:
`growth_context={registry,base_sha,work_id,proof:{artifact,verification,condition,base_sha}}`.
The condition must match the recorded blocker exactly; artifact identifies
actual new proof; independently verify it before admission, and preserve enough
remaining requests to acquire writer lease, complete protected work and close.
Do not choose maintenance when a due synthesis/structure turn needs the shared
non-discovery budget; record the backlog. Close via
`growth_receipt={status:resolved|still_blocked|not_attempted,reason}`.
A failed or unused maintenance slot consumes its turn and the same proof is
not retryable. A 429 or unknown outcome never advances growth or auto-releases;
existing termination confirmation and cooldown protocol remains mandatory.

The current round budget is not expanded: 20/slot, 80/day, one request at a
time with ≥5s gap, no external call after any 429. Before switching the live
automation's contract, merge and verify this code, then update the SAME
entrance's instructions, never create another task. Old calls lacking the
context refuse admission rather than silently select arbitrary work. The web
page reads this state without extra external polls.

## 独立周期与修订准入

在剩余非发现槽中优先处理已闭合周期补缺和有证据的修订；不能挤占两个发现配额。读取同一 exact main SHA 的完整报告与基线历史，执行 `scripts/core/synthesis_cycle.py --today <Toronto date> --state <exact scheduler-state.json>`。将选定的第一个 due unit 原样交给 `reserve(... role='synthesis', synthesis_context=unit)`（具体签名以部署代码为准），不得任意改写周期、路径、base、证据 ID 或另开调度。无 due unit 时不占用 synthesis 槽。发布必须按 SYNTHESIS.md 和写锁门禁，核对真实合并 commit；close 使用 synthesis_receipt={status:published,reason,path,merge_commit}。修订审视后无实质变化，使用 status:no_material_change、reason、reviewed_ids（严格等于已审视计划）；未完成用 status:not_attempted、reason，不推进。429/未知结果不记录完成或重试。新报告 v4 强制深度提炼门禁，旧报告保持原样。

## 四层独立生长（2026-12-31 起候选版本）

正式部署后，唯一自动入口调用最新 main 的 `scheduler_state.dispatch(..., registry, radar, base_sha, synthesis_units)`（CLI action dispatch）。以同一个 exact SHA 派生周期计划与层级任务，不再由 Agent 随意决定 role。沿用原子 reserve/CAS、write lease、原有20/80上限、5秒间隔、429即时停止；调度不额外创建任务或增加槽。普通四槽（2027-01-02 用户决定）全部在 L2 structure、L3 trend、L4 synthesis 间按最久未服务轮转，三层均无待做工作时才回落到 L1 discovery；到期缺报与待命题化优先进入各自独立队列。维护仍须满足既有三次真实发现、前置条件新证明及预算，不能挤占发现或到期层级槽。未尝试不算增长；不因层级轮转而声称完成。
- L2、L3 使用 `layer_plan` 的 exact stable key、theme、evidence_ids、fingerprint；结构优先各主干独立审视；趋势覆盖真实 cluster（候选与复核分别作为任务）。不得把旧已批准候选继续标待审。同一 fingerprint 的实质核验结案不因日期/main变化重跑。
- `layer_receipt` 支持 status: published（path, merge_commit，均需真实回读）、covered（existing_ids，明确现有覆盖）、gap（unblock_condition，明确依赖）、not_attempted；前三者包含精确 reviewed_ids 和 reason；not_attempted 仅 status/reason，不推进结案水位。实质新证据/结构打开下一次审视。429/uncertain 不写推进回执、不自动接管。
- L1 按实际已有候选与来源缺口，优先证据核查、入库及其 Agent 自主语义核验，不把所有例行层级职责堆到一个槽。已有待确认任务分配给真实责任：semantic_enrichment/source_review/relation_precision/research_gap 由 Agent 在合法槽有证据地核实；trend_review 进入 L3/L4；既有命题改写、迁移、删除、正式批准/结案等不可逆治理仍需要明确维护者授权，不把正常证据与纯新增结构审核等同人工审批。所有跨槽工作持久化稳定身份与具体阻塞理由。

通过独立复核的候选下一次 L3 进入 adopt| 工作单元，走 TRENDS.md 自主采纳门禁；无需等待用户。

## 隔离的三条线与服务端发布（2027-01-02 起，节省每槽调用）

三条线各有写锁、互不阻塞：证据线（早晚两班 star-digest：证据入库与实体）、发现线（早晚两班兼做：发现审计、信源准入）、研判线（本调度器：周期报告、趋势对照、结构）。本调度器不再承担证据入库与发现审计；四个时段都给研判三层，只有三层都没有待做工作时才分到 L1。

registry.json 不在 main 中：读 `control/derived` 分支的 `registry.json`（`derived-state.json` 给出对应 main_sha，作为 exact base），无需克隆或重建。

周期报告、趋势对照和发现审计一律用 AGENT_API.md 的「发布上传」：
1. 按 SYNTHESIS.md / TRENDS.md 完成文件后，开 `[Agent Upload] publish ...` Issue（标签 agent-upload，正文含完整文件）。不要自己建分支、开 PR、取写锁、轮询 CI、合并或释放。
2. 约 1–2 分钟后读一次 Issue 评论：若是 Publish receipt，取其中 PR 分支的 head，推同文件树提交（3 次调用：读 commit、建 commit、force=false 更新 ref）；若是 rejected，按原因修正后重新加标签，本槽内最多一次。
3. 服务端在 push quality 通过后合并、释放锁、发布 Pages 并关闭 Issue。下一槽开始时读一次 Issue 状态即可写 `layer_receipt` published（path 与关闭评论中的 merge commit）。

整个发布约 5 次调用（开 Issue 1、读回执 1、推送 3；原流程约 15 次）。研判时段预算按 SYNTHESIS.md「发布与闭环」第 4 步：准入 4 + 原文复核至多 4 + 发布 5 + 结案 4 = 17。2027-01-01 的 12 月月报正是因为 12 次原文复核用尽预算、草稿未保存而丢失；今后预算不足时先开 publish Issue 保存完整草稿，下一时段只做推送与结案。

## 趋势角色的产出优先级（2027-01-01 起）

趋势角色先领取 `bind|<命题>`（命题对照，见 TRENDS.md 3.1）：读取已核实证据与命题判据，产出纯追加 `trends/bindings/` 文件，不重开原文，一个时段可完成。其次才是信号组起草。起草时：120 天内入库核实的证据计入 `fresh_evidence_ids`，不必重开原文；只有更早的证据列入 `remaining_evidence_ids` 需要原文复核。原文复核记录按证据保存，信号组新增证据不会让已有复核作废，只把新证据加入待复核。这样既有证据不会被反复重读，预算用于产出候选与对照。

## 一次性维护额度转研究验收（仅经用户明确授权）
普通 dispatch 的 20/80、四槽和单次手工 trial 原限制不变。仅当用户明确将当天尚未使用的既有 operator-cleanup 维护预留中的20次转为一次性网络安全真实验收，才允许执行 `reserve_converted_trial`。必须使用真实当前日期及精确分钟、唯一授权 ID、真实来源维护预留 at、已消费数和 exact main registry；只能领取当前第一项网络安全 trend 工作。原维护预留与当日 reserved 总数不变，追加 trial_transfers 追溯转入20次，既不退款也不叠加，单笔预留最多转一次。原子 CAS 生成实时 trial+lease，预留完整查源/准入/收尾请求，任何429立即停止并保存租约。正常完成经确定性 close 记录历史、清除一次性 trial，恢复普通准入；429/不确定不自动恢复。只验证本轮实际工作，不凭试跑证明三层均发布；未合入不得声称生长。不可使用此通道自动增额或挤占未来普通槽。

### L3 联合复核断点
最新 main 的 registry.trends.review_groups 是待命题化的精确分组；全部 raw member/evidence 保留。layer_plan 含 group、source_urls、source_checks 和 remaining_evidence_ids。以控制分支 CAS 原子保存 partial 回执，每个检查提供实际原始 URL、发现和边界；提案和候选独立复核用不同 key/指纹，不能互相抄用。预留关闭请求；额度不足或源不可达不结案。输入变化重开。已完成联合组必须提交并验证真实候选 version:2 或 trends/dispositions 纯追加 PR 后才标 published；正式命题仍经独立复核与独立采纳。保持现有日期/槽/20次及80次上限、半数发现和周期公平轮转，不创建平行调度入口。

L3 每个工作单元的最近尝试时间优先于主干轮转，平手再按主干与密度，保证未尝试任务不被反复阻塞项挤占。完成全部 source_checks 后优先一次发布机会；发布仍阻塞即返回公平队列，不反复占槽。

## 生长健康巡检（2027-01-02 起）

`.github/workflows/growth-health.yml` 每 6 小时只读运行 `scripts/pipeline/growth_health.py`，按最新 main 与 control/insight-scheduler 台账判定五个维度：调度器 24 小时内有运行且未暂停/冷却；证据 2 天内有新核实；已结束周期的报告在 2 天宽限内发布；命题对照队列非空时 7 天内有对照；结构 8 天内有审视。任一停滞即打开或更新唯一的 `growth-health` Issue，全部恢复后自动关闭。巡检不触发 Agent、不取写锁、不写研究数据，也不计入调度额度；它的作用是让停摆当天被看见，而不是依赖人工发现。
