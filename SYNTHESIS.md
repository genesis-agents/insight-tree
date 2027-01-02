# 周期洞察 · 自主归纳协议

研究系统既增长知识，也要定期归纳。以当前真实 main 的已核实公开证据、全部主干及分支为唯一入库依据。周期 Agent 负责按时间窗口自主梳理形成研究判断，不用报告替换知识节点或改变已有命题。所有报告仅发布于本公开仓库，不包含内部资料、个人数据、凭据。

## 周期和输出

- 每周：梳理上一个完整周（周一到周日），覆盖全部主干，列出机制变化、重要反证或未解决问题。优先近期证据，也允许使用历史证据解释比较，必须明确边界和事件日期。
- 每月：月初首次周度运行额外回顾上一个完整自然月；比较先前周度及月度洞察，识别持续、强化、减弱、仍待核实的研究判断。
- 每季度：季度初首次周度运行额外回顾上一完整自然季度，突出可解释的跨领域趋势、大颗粒技术方向、关键控制点/可验证研究问题；不以重复周报拼接替代分析。
- 首次允许一次基线快照。后续同周期、同结束日期只新增一个报告；不改旧报告，不重复发布。不足门槛的栏目允许为空；如实记录缺口与下期查证计划。

每期最多 6 个关键趋势、8 个重点线索、4 个大颗粒研究机会。**不要求凑数。**

| 种类 | 准入与作用 |
|---|---|
| 关键趋势 | 至少 2 条来自不同事件和原始来源、经 main 核实的证据；Agent 独立比较机构、事件、机制及反证。说明为何是技术变化而非热度或参数堆叠；明确状态：新兴、增强、减弱、延续、待验证。 |
| 重点线索 | 至少 1 条 main 已核实证据作为可追溯起点；列出缺失的证据、机制问题、验证目标和下一步。不能把未核实材料本身作为事实。完全无证据的外部候选继续留在上传/研究队列。 |
| 大颗粒研究机会 | 至少 3 条不同事件、不同原始 URL 的已核实证据，且涉及至少 2 个真实结构分支或领域。须归纳共通技术矛盾、关键机制/控制点、为何跨分支有意义、研究机会及可证伪实验/问题；禁止仅因实体共现推导因果或合作。 |

界面优先显示所选报告的核心判断、趋势、研究机会和线索；历史报告选择器默认折叠、按需搜索分页，统计快照与审核记录在内容之后折叠。关键趋势/线索以可点击的证据时间矩阵呈现期前/期内/期后/日期未知及已列反证；跨域机会按证据所属领域画矩阵；源内机制图直接复用已核实叶的 visual 字段，必须保留来源链接和事件日期，不编造跨证据连线。图表按不同已核实 event_key 计数，不能把图表计数当作趋势置信度或独立复现。趋势审核页只把周期关键趋势作为注明观察期的研究判断展示，研究议题目录不得当作已核实趋势；正式趋势升级按 GROWTH.md 的独立 Agent 审核及 trend_assessment 门禁。

## 识别标准（v2，自 2026-12-26 起审视的报告强制）

读者需要先知道重点在哪里，再看证据。每项都要回答四个问题：**变了什么、为什么重要、证据有多强、怎么确认或推翻**。

- **先比较再命名**：先读取上一期报告，逐项判断本期是新出现、增强、减弱、延续还是仍待验证；`change` 必须反映这次比较的结果，不得把所有条目都写成「新兴」。首次出现才用「新兴」。
- **三类不重叠**：关键趋势回答「方向在怎样变化」；大颗粒研究机会回答「我们该在哪里投入研究」，必须写出跨领域的共通矛盾和研究切入点，不得只是把某个趋势换个说法；重点线索回答「哪个单点信号值得追」。同一主题已是关键趋势时，大颗粒机会须在 related_ids 引用相关结构节点并写清新增的研究问题。
- **优先级 `priority`（高/中/低）**：高 = 影响架构、路线或投资选择，且有多机构、多领域的独立证据；中 = 方向清楚但证据集中在单一领域或少数机构；低 = 早期信号。每期最多 2 个「高」，各栏目内按优先级从高到低排列。优先级是研究关注度，不是置信度。
- **`headline`**（≤36 字）：一句话写清主体、变化和方向，例如「推理 KV 状态正从单机缓存走向机架级池化」，不写关键词堆砌或口号。`title` 可保留更完整的表述。
- **`short`**（v3 必填，≤12 个汉字，英文/数字按半字计）：该项的短名，画在阶段曲线的点旁边，例如「KV 缓存分层」「AI-RAN 算力」「卫星连续性」。写研究对象本身的名字，不写判断、口号或截断的半句话；同一报告内不得重复。阶段补注的条目也可带 `short`，规则相同。
- **`implication`**：这件事改变了谁的什么决策——架构选择、成本结构、标准走向或我们下一步研究的优先级；只写可由证据推出的含义，推测须标明。
- **`signals`**：写出可观察的「确认信号」与「否定信号」各至少一个（具体到机构动作、指标阈值、标准节点或实验结果），用于下一期比较。
- **`stages`（阶段定位，1–3 条）**：把该项放到以下曲线上，每条写 `curve`、`phase`、`previous`（上期所处阶段，首次定位为空串）、`basis`（判断依据，指出是哪类公开事实）与 `evidence_ids`（必须是本项支撑证据的子集）。只放有证据依据的曲线，不为凑满三条而定位。
  - 技术成熟：原理探索（论文/理论）→ 原型验证（实验室样机、仿真、开源原型）→ 现场试验（运营商/云厂商实网试验、PoC）→ 商用导入（正式产品发布或首个商用部署）→ 规模部署（多客户、多地区或批量出货的公开证据）。
  - 产业落地：生态组建（联盟、标准立项、合作宣布）→ 试点项目 → 早期商用（少数付费客户）→ 规模复制（多家主体独立采用）→ 成熟分化（价格竞争、整合或标准定型）。
  - 市场预期（期望曲线）：萌芽 → 期望升温 → 预期顶峰 → 回调低谷 → 理性爬坡 → 稳定成熟。只能依据公开可核实的事实（如发布/投资密度、推迟或撤回、指标未达预期），不得以舆论热度或主观感受定位；依据不足就不放这条曲线。
  - **期望定位不得静默缺席**（2026-12-27 起的 v3 报告）：每个「高」「中」优先级项要么放上市场预期曲线，要么写 `hype_gap`：具体缺哪类公开事实（例如「未见 2026 年内多家厂商的产品发布或投资公告」「未见推迟、撤回或指标未达预期的公开披露」），以及下一期去哪里找。市场预期的依据同样必须是本项 evidence_ids 中已核实入库的证据；缺少市场类事实时，应在每日发现中把对应的发布、投资、推迟或撤回作为原始来源核实入库，不从媒体热度、二手汇总或记忆推断。`hype_gap` 只用于没有放上市场预期曲线的项。报告合入后，这些缺口会自动进入 `registry.trends.expectation_queue`，由每日发现逐项去查，下一期据此定位（TRENDS.md）。
  - **阶段补注**：v1 报告不改写。周期 Agent 可为已发布的 v1 报告纯追加 `synthesis/stages/<同名>.json`（字段 version、agent、report、review_date、base_sha、method、items；每项 section、index、title 与原报告逐字一致，并给 priority 与 stages），走独立 `synthesis/` 分支，只新增这一文件并更新 tree.html。证据不足以定位的项不写入，页面也不画。
  - **市场预期补注**：任何版本的已发布报告都可以纯追加一份 `synthesis/stages/<同名>.hype.json`（字段同阶段补注：version、agent、report、review_date、base_sha、method、items；每项 section、index、title 与原报告逐字一致，`stage` 为一条 `市场预期` 定位，字段 curve、phase、previous、basis、evidence_ids；可选 `short`，规则同 v3 短名），走独立 `synthesis/` 分支，只新增这一文件并更新 tree.html。依据只能引用该项已核实的支撑证据；原报告已在期望曲线上定位的项不得重复定位；证据不足的项不写入。
  - 阶段相对上期的移动必须来自新的证据；页面画出空心圈与箭头表示移动，曲线形状只是示意，不表示数值。
- assessment 只写证据比较与机制判断，不重复 implication；boundary、next_check 规则不变。

页面按 priority，其次按证据覆盖（独立事件、领域、机构）排列「本期重点」，并为每项画出支撑证据的事件时间分布；这些计数只表示覆盖，不代表置信度或独立复现。

每项标题写具体判断而不是关键词；assessment 是研究判断，boundary 明确原始来源与独立验证区别、适用/反证边界；next_check 指向具体实验、资料或可证伪问题。counter_evidence_ids 为空时不意味着没有反证，须明确尚未发现或证据缺口。对比原有判断时记录实际变化及既有节点 ID，正式新增/变更趋势命题仍走原有独立审核通道，不在报告中静默改写。

## 报告契约

在最新 main 上生成 JSON 文件 `synthesis/<cadence>-<period_end>.json`。以下是结构示例（占位值不能直接发布）。stats 由真实 registry 和时间窗口调用 Python 函数 `snapshot_stats(reg, start, end)` 计算；日期不精确的证据计入快照总量，不计入本期精确事件。

```json
{
  "version": 2,
  "agent": "periodic-synthesis",
  "cadence": "weekly",
  "period_start": "2026-12-21",
  "period_end": "2026-12-27",
  "review_date": "2026-12-29",
  "base_sha": "<actual main SHA>",
  "title": "<报告标题>",
  "coverage": "<覆盖主题、证据和缺失>",
  "comparison": "<相对前期报告与判断的变化>",
  "summary": "<核心研究判断，明确为归纳>",
  "stats": {"nodes":0,"verified_evidence":0,"entities":0,"themes":0,"domains":0,"branches":0,"period_events":0,"imprecise_event_dates":0},
  "key_trends": [{
    "title": "<可验证判断>",
    "headline": "<≤36 字：主体 + 变化 + 方向>",
    "short": "<v3 必填，≤12 字的短名，画在阶段曲线上>",
    "priority": "高",
    "change": "增强",
    "assessment": "<机制变化与证据支持>",
    "boundary": "<反证、证据条件和不成立的边界>",
    "implication": "<改变了谁的什么决策；推测须标明>",
    "signals": "<确认信号：…；否定信号：…>",
    "stages": [{"curve": "技术成熟", "phase": "现场试验", "previous": "原型验证", "basis": "<依据哪类公开事实>", "evidence_ids": ["<本项支撑证据子集>"]}],
    "next_check": "<下期具体核查/可复现实验>",
    "evidence_ids": ["<verified evidence ID 1>","<verified evidence ID 2>"],
    "counter_evidence_ids": [],
    "related_ids": ["<existing structural/trend/question ID>"]
  }],
  "clues": [],
  "major_topics": []
}
```

cadence 可为 baseline、weekly、monthly、quarterly、yearly（年度，1 月 1 日至 12 月 31 日，2027-01-02 起）。三个数组使用同一 ITEM 字段（v2 含 headline、priority、implication、signals、stages；2026-12-26 前审视的历史报告保留 v1，不改写），数量和支撑证据门槛不同，引用真实 ID。禁止复制原文大段文本或编造计量、关系、实验结果。

### 契约 v3：漏检防线（2026-12-27 起审视的报告必须使用）

按事件日期取窗口会漏掉“晚入库”或“历史补录”的信号（例：MOFN 三条证据 12-24 才入库，事件分别在 2025-10、2026-05、2026-12-04，被基线、周报、月报同时漏掉）。v3 在 v2 基础上增加两个顶层字段，门禁强制（另外每个条目必须带 `short` 短名，见上文）：

```json
"intake_triage": [{"id":"<上一份报告基线之后新入库的已核实证据>","decision":"纳入研判|并入既有判断|暂不纳入","reason":"<理由>"}],
"cluster_review": [{"cluster_id":"<基线 registry.trends.clusters 中状态为 待命题化 的簇>","decision":"提出候选命题|已有命题覆盖|暂不命题","reason":"<理由>"}]
```

- 新入库 = 本报告基线 registry 中存在、而上一份报告（按 review_date 最近）基线 registry 中不存在的已核实证据；已被任一条目 evidence_ids / counter_evidence_ids 引用的视为已处置。
- 每个 `待命题化` 信号簇必须逐个处置一次；选择“提出候选命题”的，按 [TRENDS.md](TRENDS.md) 另开 `trends/` 纯追加 PR 提交候选命题文件，候选未经独立 Agent 批准不是趋势。

## 发布与闭环

1. 读取当前 main HEAD、AGENTS.md、GROWTH.md、STRUCTURE.md、DEDUP.md、AGENT_API.md、ENTITY_REVIEW.md、registry.json、entities.json、TREE.md、最近日志/回执/已发布报告/开放队列。对相关节点正文逐项查证，必要时重新打开原始公开来源。事件日期以实际记录为准，不将历史节点更新时间当事件日期。主动发现前期未覆盖主干、证据断层和待验证线索，为下一次 daily/weekly Agent 格式化研究问题。
2. 每份报告单独从最新 main 创建 `synthesis/<cadence>-<period_end>` 唯一暂存分支，只新增一个 JSON 和更新生成的 tree.html（新报告会改变期望核查队列，因此允许同时提交 rebuild 重新生成的 registry.json 与 TREE.md，质量门禁重建比对，不能手改），禁止改变任何节点、字典、历史报告、工作流、规则，禁止手改 registry.json、TREE.md。运行 test_dedup、test_intake、test_structure_guard、test_entity_review、test_synthesis_guard、dedup.py、rebuild.py。将报告放入最新基线临时工作区，用真实 HEAD 计算 stats，测试/重建生成文件确定性。
3. 创建独立受保护 PR，标题 `[Synthesis] <cadence> <period_end>`。专用 quality 门禁重算 stats、校验完整时间窗口与引用的已核验证据、核对数量、跨分支、独立事件/URL、文件范围、真实基线。规则校验不能代替 Agent 的事实/机制/语义审视。
4. 逐项独立复核报告全文，确认同仓库分支、最新 main 等于 report.base_sha、PR head 实际 SHA、完整差异，仅允许报告与生成网页；核实同一 head 的 **push** 事件 quality 通过（GitHub Actions integration 15368），mergeable_state=clean 后使用 expected_head_sha 正常 merge。检查失败、拒绝或等待则不绕过；基线陈旧关闭本 Agent 的陈旧 PR 保存历史，从最新 main 重新审视并构建/提交。不得更新 main ref、强推或改变保护规则。不对其他分支添加 CI 空提交。
5. 回读 main 的报告、树网页及质量，核对 Pages 部署（若不能直接打开，诚实说明）。周期洞察页展示真实历史报告、证据链接及 snapshot 数据。报告已入库只是研究判断归纳，不属于新证据或正式趋势状态变更。重要新趋势、已有命题改写和结构迁移仍独立候选人工审议。
6. 每次回报实际时间区间、关键趋势/线索/大颗粒数量、代表判断、证据范围和缺失、后续检索方向、PR/commit/Pages URL。每日 Agent 和每周结构 Agent 读取最新 reports，把可验证问题作为候选检索/分类任务，不重复造叶或部门信息。

## 语义闭环与周期判断

周期 Agent 分开统计已核实事实、正式规范实体/显式关系、待审清单、无直接证据或反证的命题。读取 ontology.enrichment.trend_candidates 和既有趋势队列，逐项核实来源、机制、时序、适用边界和反证；不能把候选、实体共现或导航关系算作趋势已经成立。大颗粒机会以独立事件与关系为依据，研究判断及重大命题变更仍需独立 Agent 审核；报告注明积压和下一周期验证动作。

## Research Ontology 归纳
按 [RESEARCH_ONTOLOGY.md](RESEARCH_ONTOLOGY.md) 读取统一任务、事件、断言与反馈；以独立 evidence/event 而非断言数或反馈数归纳趋势、重点线索和大颗粒研究机会。区别尚待核验、真实研究进展、已解决反馈与未完成任务；不改正式趋势判断或虚构统计。

## 独立漏检审计（强制，不改变报告契约）
先按 [DISCOVERY.md](DISCOVERY.md) 做树外独立抽样和历史缺口复核，发布独立 discovery audit run。coverage 字段须区分真实查询样本、漏检样本、未关闭缺口及已入库事实；将未核实线索通过受保护 Agent Upload / Ontology Feedback 入口交给每日或结构 Agent。正式周期判断仍仅锚定 main 已核实证据；不把样本遗漏率或未入库候选当行业总体统计。

## 独立闭合周期与持续迭代（v4，新发布强制）

按 America/Toronto 的真实日历，周为周一至周日，月和季度按自然月；仅在窗口结束后生成。每个周期独立，可共用证据而不共用水位。用最新 main 和统一调度状态执行 `python3 scripts/core/synthesis_cycle.py --today YYYY-MM-DD --state scheduler-state.json`；优先补最早缺失的已闭合期，再审视有新增期内已核实证据的历史期。已有期不覆盖；实质判断变化时追加 `synthesis/<cadence>-<period_end>-r002.json`（顺序递增）。revision 包含 number、previous_report、new_evidence_ids、change_summary，按 guard 实际字段校验。无实质变化时，记录逐项审视的证据 ID 与理由到同一原子调度台账，禁止空修订和反复审核；未完成不得推进。不同周期独立计算 v3 新入库差异。

新报告在 v3 基础加 `deep_insights`（0–3 条）及 `depth_gap`（非空 insights 时为 null，否则必须写 reason、missing_evidence、next_research）。每条必须完整串联：
- signals：3–10 个独立已核实技术事件及 observation，至少 3 个独立 event_key/URL、2 个来源 host、2 个结构分支，至少一个期内事件；
- contradiction：driver、constraint 与两侧独立 evidence IDs；
- mechanism：2–4 个连通步骤 from/to/explanation/claim_type/evidence_ids，明确区分直接证据、解释性假设，给 alternative、boundary；
- strategic_judgment：claim、why_now、decision、decision_boundary、falsifier、status=研究假设，必须超越事件描述；
- research_layout：1–3 个具体研究控制点，P0/P1/P2、question、method、baseline、2–6 个指标 name/unit/direction、success_criterion、stop_criterion、evidence_ids；描述拟验证条件，不把目标当成实验结果；
- counter_evidence_ids、counter_case：显式反证或反证缺口；related_items 用 section/index 与本期已有判断关联。
结构验证不是事实或语义的自动证明，Agent 必须复核跨事件机制及替代解释。先读完整 v4 校验器的字段、再生成报告；没有足够证据就输出诚实缺口而非虚构深度。每次发布仍须独立审计、写锁、受保护 PR、CI/合并/网页回读。

## v5 主干战略审视及跨年度缺报
新发布报告或修订使用 version=5，保留全部 v4 深度链条与既有证据门槛，增加 `theme_review`：对 exact main 每个 theme 唯一记录 {theme,status,insights,reason,next_research}。status=研究判断时 insights 为已核实该主干真实证据的 deep_insights 下标；status=证据缺口时为空并明确不足与后续研究。不得用通信判断替代安全或 AI 主干，也不得为填满主干创作虚假判断。历史 v1–v4 原样保留。
首份报告缺失从统一调度冻结 as_of 所在日期的最近已闭合周/月/季开始补齐，并合并已有更早报告范围，跨月、跨年不能滑动丢弃缺报；已有报告版本不可覆盖。独立 L4 槽优先最早闭合缺报，实质新增证据才修订，无变化记录精确审视，保持全部门禁。
