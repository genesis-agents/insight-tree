# 趋势生成与指标演进机制（TRENDS.md）

目的：让趋势判断**系统地、可审计地**从已核实信号中产生，而不是靠周期 Agent 临场挑选；同时让芯片容量、链路速率、频谱、营收、模型规模等数值**按时间持续积累**。本机制只组织已核实证据，不制造事实，不放松任何既有门禁。

## 一、五段流水线

```
已核实信号 ──► 信号簇（自动） ──► 候选命题（Agent） ──► 命题（独立 Agent 批准） ──► 追踪 / 结案（独立 Agent）
   证据叶 + 指标观测        scripts/core/trend_engine.py      trends/candidates/        trend 节点 proposition      verdict
```

| 阶段 | 由谁产生 | 存放 | 门禁 |
|---|---|---|---|
| 信号 | 每日 Agent（AGENT_API.md 入库） | `nodes/e-*.md`；数值映射到 `metrics/observations/` | intake / ontology / 指标校验 |
| 信号簇 | `trend_engine.py` 在 rebuild 时确定性计算 | `registry.trends.clusters` | 只是“应一起审阅”的提示，不是事实、关系或趋势 |
| 候选命题 | 周期 Agent / 结构 Agent | `trends/candidates/YYYY-MM-DD-<slug>.json`（纯追加） | 字段齐全、≥2 个独立事件、≥2 个信源 |
| 命题 | **独立 Agent 批准**后的候选 PR | trend 节点 frontmatter `proposition` | 新 trend 节点必须带 `proposition.approval`；未批准不得合入 |
| 结案 | 到期后独立 Agent 审核 | trend 节点 `verdict` | 结论须引用已核实证据 |

### 1. 信号簇（自动发现）
在最新事件日前 730 天内，同时满足：≥3 个独立事件、≥2 个发布方域名、近 180 天仍有新信号。两类：

- **范围标签簇**：一个尚未命题化的方向/分支/领域，其直属证据已足够拆成具体命题（例：「跨数据中心光互联」下 7 条信号）。
- **实体簇**：同一个具体的技术/产品/概念/标准实体，跨 ≥2 家机构反复出现（例：MOFN 被 Lumen、Ciena、Zayo 先后公开）。出现在超过 6% 证据中的通用概念视为范围标签而跳过。

状态：`待命题化` → 有候选时 `候选待批` → 全部信号已挂入命题时 `已有命题`。

### 2. 命题契约（`proposition`）
一个合格命题必须说清“谁、做什么、到何时、什么算成立、什么算推翻”：

```json
{"claim":"至 YYYY-MM-DD，<具体主体> 将 <可观察的变化>",
 "actors":["具体机构"], "mechanism":"为什么会发生",
 "horizon":"YYYY-MM-DD", "confirm":"可观察的成立判据", "refute":"可观察的推翻判据",
 "indicators":["metrics/indicators.json 中的指标 id"],
 "approval":{"date":"YYYY-MM-DD","basis":"独立 Agent 审核记录"}}
```

- 领域名、技术名词（如“跨数据中心光互联”“相干光演进”）**不是命题**，只能作为范围标签。
- `scripts/core/trend_engine.py` 冻结了 38 个历史方向（`LEGACY_DIRECTIONS`）；除此之外任何 trend 节点没有经独立 Agent 批准的 `proposition` 都会使 rebuild 失败。历史方向在「命题追踪」页显示为“待命题化”，逐个拆分，每次拆分都是候选 PR。
- 候选文件不含 `approval`；只有独立审核 Agent 明确批准后，才在独立候选 PR 中创建 trend 节点、写入 `approval` 并按需迁移证据父节点。提案 Agent 不得自批；必须引用已合入的独立审核记录。

### 3. 追踪与结案
rebuild 为每个命题计算：支撑信号数、独立信源数、近四季度信号分布、最新信号日期、距期限天数，状态为 `追踪中 / 临近期限（≤90 天）/ 已到期待结案 / 已结案`。到期后由独立 Agent 依据成立/推翻判据写 `verdict`（成立、部分成立、推翻、延期），必须引用已核实证据。

### 3.1 命题对照（支持 / 反证 / 无关，自动持续）

已批准命题只有在新事实被逐条拿来对照时才会生长。规则（`scripts/core/proposition_binding.py`）：

- **相关的判定是确定性的**：证据位于命题所在分支之下，或与命题文本（主张、机制、主体）共享一个规范实体；覆盖全库 8% 以上证据的泛化实体（如 NVIDIA、KV Cache）不作为相关依据。已挂在命题节点下的证据视为已对照。
- **入库时对照**：新证据与任何已批准命题相关时，提交必须带 `proposition_review: [{id, stance, rationale}]`，stance 为 `支持`、`反证` 或 `无关`，rationale 至少 20 字，写出起决定作用的事实；缺少则回执为 `held_proposition` 并列出需对照的命题。立场由读过原文的 Agent 判断，规则只决定“要不要问”。
- **历史对照**：一年内相关但未对照的已核实证据进入 `registry.trends.binding_queue`。调度器趋势角色优先领取 `bind|<命题>` 工作单元（每单元至多 15 条，无需重开原文），在 `trends/` 分支纯追加 `trends/bindings/<日期>-<slug>.json`（version、agent、review_date、base_sha、items[{evidence_id,id,stance,rationale}]）；门禁要求每项都是最新 main 队列中的真实待对照项，同一证据与同一命题只能对照一次。
- 支持计入命题证据与发布方，反证单独列出并显示理由，二者都更新“最近信号”。反证不自动推翻命题；是否修订或结案仍按第 3 节由人工审核。

## 二、指标演进

- `metrics/indicators.json`：指标目录。每个指标有固定单位、定义、可比性说明、挂靠节点和公开采集信源。新增指标可纯追加；既有指标的单位、定义、可比性冻结（`trend_engine.py --append-guard`）。
- `metrics/observations/YYYY-MM-DD-<slug>.json`：纯追加的观测映射。每条观测**只能**引用一条已核实证据上已有的 `metrics` 标签，数值必须在该指标原文中出现，日期取证据事件日，并标注来源等级（标准规定、厂商规格、厂商自报、厂商宣布计划、独立实测、监管文件、财报披露、论文自报）。
- 覆盖状态：`未覆盖`（0 点）、`单时点`（只有一个日期）、`时间序列`（≥2 个不同日期）。同一天的多个值只是快照，不算序列；不同对象的点不连线。
- 回填历史：按指标的采集信源查原始公开页面，先按 AGENT_API.md 作为普通证据入库（历史事件允许，须写明核实方式）。严禁从二手汇总或记忆填数；SemiAnalysis、Epoch AI 等研究机构数据库只作“去哪里找”的线索，数值以厂商/标准组织/监管文件原文为准。

### 自动生长机制（数据如何每天自己长）

1. **入库即上曲线**：证据的 `metrics` 条目可带 `indicator`、`number`、`basis`、`subject`（可选 `as_of`，如财季截止日）。入库服务端校验指标存在、数值在原文 `value` 中出现、来源等级合法；合入 main 后 `rebuild` 自动把它算作该指标的观测点，不再需要单独的映射 PR。`metrics/observations/` 仍可用于给历史证据补映射。
2. **采集队列**：每个指标有更新周期 `cadence`（季度 100 天 / 代际 450 / 发布 90 / 标准周期 540 / 年度 400 / 事件 180）和采集方法 `collect`。`rebuild` 生成 `registry.trends.indicator_queue`：未覆盖、只有一个时点、或最新数值超过周期的指标进入队列；同一状态内最久没查过的排前面（读取 discovery 运行记录里的 `indicator_checks`），避免某项长期被跳过。
3. **强制执行**：自 2026-12-27 起，每个 `cadence: daily` 的 discovery 运行必须带 `indicator_checks`，至少覆盖队列中的 3 项（不足 3 项则全部），每项写明实际打开的页面、结果（找到数值 / 无新数值 / 来源不可达）和说明；“找到数值”必须关联到携带该数值的证据候选。缺失则 discovery 门禁失败、不能合入。
4. **期望核查队列**：rebuild 同时生成 `registry.trends.expectation_queue`，包括三类：
   - 每个已批准未结案命题的成立与推翻判据；
   - 各类周期报告最新一期中还没放上期望曲线的项（`hype_gap`）；
   - 定位依据超过 120 天的项。

   同一类内最久没查过的排前面。每日 discovery 自 2026-12-28 起必须带 market 检索路径，并在 `expectation_checks` 记录至少 3 项核查（DISCOVERY.md）。找到的事实作为普通证据入库后，周期 Agent 下一期用它定位或更新期望曲线、判断命题进度。这样期望定位不再依赖临时的独立 Agent专项检索。
5. **只收原文披露**：出货量等多数厂商不公开的数字，宁可长期“无新数值”，也不填估算；以集群规模、GW 承诺、财报营收等可核实的相关量反映同一趋势。

## 三、各 Agent 的职责

- **每日 Agent**：入库时为有原文数值的证据填写 `metrics`，能对应指标的直接带上 `indicator/number/basis/subject`。每日先处理 `registry.trends.indicator_queue` 前列（至少 3 项），结果写入 discovery 运行的 `indicator_checks`。
- **周期 Agent**（SYNTHESIS.md v3）：报告必须包含 `intake_triage`（上一份报告基线之后新入库的每条已核实证据：纳入研判 / 并入既有判断 / 暂不纳入 + 理由）和 `cluster_review`（基线上每个 `待命题化` 信号簇：提出候选命题 / 已有命题覆盖 / 暂不命题 + 理由）。决定“提出候选命题”的，另开 `trends/` 纯追加 PR 提交候选文件。
- **每周结构 Agent**：按信号数从高到低处理待命题化的历史方向，为每个方向提出 1–4 个候选命题。
- **独立审核 Agent**：审批候选命题；批准后由 Agent 开候选 PR 创建命题节点；到期结案。

## 四、门禁与分支

- 候选与观测文件纯追加，路径变更由 `python3 scripts/core/trend_engine.py --append-guard` 在非 main 分支检查；内容校验在 rebuild 中执行（任何分支都会跑）。
- 候选命题 PR 使用 `trends/candidates-<date>` 分支，只新增候选 JSON 与生成的 registry.json、TREE.md、tree.html。观测映射使用 `metrics/obs-<date>` 分支。两者都须走写锁、latest main、required quality、expected_head_sha。
- 命题节点创建、证据迁移、结案属于“重大趋势命题与既有结构修改”，只能是候选 PR，未经独立 Agent 审核批准不得合并。

## 自主趋势研究与审核责任（四层独立生长）
候选历史记录与正式命题逐项按 exact parent 和完整 proposition 内容对账；匹配真实批准记录即为已批准，不再显示等待确认或重复审核。未命题化信号是 Agent 的工作，不是用户待办。L3 由 scheduler dispatch 独立分配：对真实信号簇形成候选、并入现有命题或说明证据缺口，逐个持久化指纹与处置，不要求整轮消耗全部29项。真正新增候选继续走原候选门禁及纯追加受保护 PR。
候选发布后由不同职责的后续 trend-review-agent 独立重新读原始来源、核对候选的全部证据、检索反例及替代机制，在 `trends/reviews/YYYY-MM-DD-<slug>.json` 纯追加审视。通过更强门禁（至少3个独立原始事件及URL、2个信源域、逐条审视、反例检索、边界、确认/推翻判据）可标为 **Agent研究追踪**，无需用户逐条确认；不足为继续补证或明确拒绝。真实审视路径与合并 SHA 可追溯。Agent研究追踪是一种独立可持续的研究假设，不伪造历史人工 approval，不等同已批准正式命题或证实事实；正式命题治理（批准、结案、迁移与改写）由独立 Agent 按原高门槛执行。后续 L3/L4 按实际新证据持续更新其研究判断。具体字段与发布范围以 trend_work_guard.py 为准。

### 正式命题的 Agent 自主采纳
提案 Agent 与审核 Agent 是独立职责，不得同一提案自批。通过独立复核的候选进入 L3 采纳任务，另开 trends/adopt-* 受保护 PR，仅新增 trend 节点与派生索引，禁止迁移证据或修改旧节点。审批字段为 {date,basis,mode:"agent",review:"trends/reviews/...json"}；精确引用已合入且复核通过的记录；命题与父节点必须与候选完全相同；related 必须引用原始证据。命题正式进入追踪时状态仍为待核实，不代表事实成立。trend_work_guard.py 验证最新 main、独立审核记录、范围和纯新增；trend_engine.py 重新验证完整关联并将复核证据纳入命题追踪。结案、已核实状态提升及历史结构/关系修改继续另案独立审核、反证、原门禁及受保护 PR，不能依据本采纳通道直接执行。不存在日常研究必须等待用户确认的队列。

### 联合复核与深度提炼（自动续跑）
`registry.trends.review_groups` 保留每个原始待命题化簇与独立证据 ID；同主干、至少 3 个共同证据且显著重叠的簇以 complete-link 组成联合复核任务。它只是检索工作合并，不是语义、事实或命题自动归并。Agent 逐个成员给出 joint（共同判断）或 separate（单独续跑）及实质理由；不能因重叠压掉不同机制。正式命题覆盖须有全部精确证据，不再因有子命题就把后续新信号标已覆盖。

提案 Agent 在同一 L3 原子租约内按 `layer_plan.remaining_evidence_ids` 逐条打开原始 URL，保存 evidence_id/source_url/finding/boundary。按真实请求余额预留关闭和发布操作；未完成用 `layer_receipt:{status:"partial",reason,source_checks:[...]}` 原子续跑，已核验 ID/URL 不重复计入同任务，输入变化自动失效。独立审核 Agent 的检查点使用不同候选路径/指纹，必须重新开放原文并实际查反例，不借用提案检查结果。无法访问或429不算已核验。每个合法槽最多20次、日80次，仍保留一半发现槽。

新候选必须为 version:2，原有字段不变，另含 group_review：完整 members 与 fingerprint（exact current review_groups）、逐条 evidence_checks、member_reviews（每成员 key/decision/reason）、contradiction（核心矛盾）、mechanism（共性机制）、strategic_judgment（战略判断）、research_layout（研究布局及可检验路径）、alternative（替代解释）、boundary（局限）、reason（处置依据）。对每个成员明确 joint 或 separate，不用模板填充或空洞趋势。候选 evidence_ids 只选真实支撑该命题的证据；独立审核必须复核全部 group_review 原文及反证，后续仍按已合入独立复核采纳，不降低门槛。

已有正式命题完整覆盖或确不具备独立命题条件时，提案 Agent 用独立 `trends/dispositions/YYYY-MM-DD-<slug>.json` 纯追加 PR：version:1, agent:"trend-proposal-agent", review_date, base_sha, decision（已有命题覆盖/暂不命题）, group_review（同候选）, existing_ids（真实正式命题ID，暂不命题为空）, reopen_condition（可观察的补证触发条件）。联合组结案必须有真实合入候选或处置记录，不允许控制台账 gap/covered 代替公开审计。独立候选拒绝也可标暂不立项，但新证据改变成员指纹会重新排队。独立复核通过前不声称正式命题成立。

UI 区分报告 `cluster_review`、实际引用覆盖和知识树候选/正式命题状态。周期报告已归纳不等于已命题化；单组可显示已归纳·待命题化、待增量研判、待归纳、待Agent复核、研究追踪中、正式命题、暂不立项。历史报告不改写。
