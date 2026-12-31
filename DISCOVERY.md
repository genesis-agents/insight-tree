# 双循环发现与历史补全协议 v1

## 目标与边界
发现面 (Discovery) 必须在现有树之外寻找信号；验证面 (Knowledge) 继续使用原有 AGENT_API / DEDUP / ENTITY_REVIEW / ONTOLOGY / STRUCTURE / SYNTHESIS 及分支保护。发现候选不是证据、实体、正式趋势或真实部署；未核实候选不能写入 nodes。严禁内部资料、个人资料、凭据。只限本仓库公开材料。

## 1. 每日执行顺序（替代旧的“先全量本体补齐，再做新发现”）
1. 读 main 的 TREE、registry、radar.json、discovery/runs 最近记录与旧候选；运行 `python3 scripts/guards/discovery_guard.py --coverage --as-of YYYY-MM-DD`（或等价读取计算）。记录真实基线。已有待合格入库 PR 仍优先尽快合入以避免陈旧；但必须先完成发现检索，不能让历史语义治理消耗全部发现额度。
2. 四条独立检索路径，每次至少尝试一次，不以结果数量为目标：
   - open：不用已有节点名、标签、MOFN 或指定名词作为唯一入口；由 AI/通信客户需求、架构变化、部署约束等宽问题搜索，主动追查陌生术语、邻接领域、反例，至少一次来源/概念扩展，不受现有分类限制。
   - industry：扫描 source radar 中到期或低覆盖机构角色，兼顾运营商/光纤业主、客户/云、设备商、标准/产业联盟、部署/服务/融资/监管。至少一个具体原始网站/来源；二手材料只用于线索，不作为事实证据。
   - science：论文/专利/标准/开源/可复现实验，既查既有分支也查机制空白，区分预印本和生产。
   - historical：30/90/365 日分层回溯，优先从 coverage 的最久未实际查询 group/window、缺证据议题及既有 held/gap 候选选择；查 365 日时优先 91–365 日区间，90 日优先 31–90 日，30 日优先 4–30 日；必要时追溯更老的概念起点。不要用今天的核实日代替历史实际事件日。逐组轮换，不声称整个历史已补齐。
3. 每一条查询写实际 query、lane、group、日期边界、实际打开的公开 URL、筛选后的候选及每条处置（不记录未看过结果；标记 partial/blocked、索引延迟、分页和工具限制）。搜索结果有限只是样本，绝非全网召回率。新名称/来源若有独立事实，追查其客户、竞争/替代、技术机制和历史；同时留反证。尽可能比较至少一个既有来源与一个此前未进入证据库的来源。打开源后才核实日期/事实；查不到日期保留 held。每条查询必须能追溯到候选，或说明为什么零候选。
4. 把每个已审候选分类：published（实际 main 已核实叶且对应 intake 回执/合入 PR）、submitted（上传 Issue 已建但未合入）、duplicate（已有叶/同事件，明确参照）、held（不确定/原文不可读/需补证，明确 next_check）、rejected（不相关、非独立事件或无价值，说明原因）。不凭新闻标题或候选名称发事实。缺合适分类的已核实证据先放最接近父节点，related 关联；另建真实 [Ontology Feedback] Issue(kind=gap)，把具体独立问题、边界、原始网址交给结构 Agent。候选新结构/类型/重大趋势按原门槛，不随意造节点。
5. 通过原 AGENT_API Issue 入库；质量、语义清单、事件去重、实体消歧、latest-main + push quality 15368 + clean + expected_head_sha 保持不变。重复/held/失败留痕；合并成功重新读取 main，完成实体及关系可验证的自主后续处理。未知谓词、既有事实修订、正式趋势保持原审核权限。先保障新发现和真实历史缺口，再在剩余资源治理历史语义。不能修改保护、强推、绕过检查。
6. 运行后把查询、样本处置、候选/已合入证据与缺口记录写入单一 `discovery/runs/YYYY-MM-DD-<slug>.json`，使用**入库结束之后**实时 main HEAD 作为 base_sha；记录独立 scan_base_sha。所有链接只指向真实对象。由新独立 `discovery/run-YYYY-MM-DD-<slug>` 分支纯新增这一文件，运行 guard、原全套 quality、确认 diff 仅新增该文件（其核查记录会更新队列，允许同时提交由 rebuild 重新生成的 registry.json、TREE.md、tree.html；质量门禁会重建比对，不能手改）、main 基线不变、push quality 15368 success、clean，正常 PR 合入（无需人工审核），每次复读 main。禁止修改历史日志、规则、源码、索引或知识节点，禁止在该分支空提交触发修复。失败时保留真实待办而非造日志；若 main 前进，在新基线审核已合入标识后重做该审计 PR。审计不是新增事实，也不计为树叶增长。

## 2. 动态雷达与优先级
`discovery/radar.json` 是起始责任矩阵，不是白名单、不是声明来源存在已部署抓取器。9 组覆盖供给与需求、科学/产业，并以 security 独立覆盖网络安全与AI安全；列出的种子域仅为计划入口，必须实际打开才记访问。不得用现有树或域名单限定 open 检索。新信源/领域连续出现后提交单独雷达规则变更候选，未经授权不自行修改采集规则。每天根据日志计算每个源域实际访问新鲜度、每个 group × 30/90/365 最近 completed 样本、pending/held 队列；partial/blocked 不重置完成时间。到期计划与未检索缺口与“无事件”区分。
当源太多时优先最久未访问、高技术影响、低覆盖议题及时效性；每轮应说明实际扫描范围和未覆盖清单。覆盖不能等同于对全部事件的完整召回。

## 3. 独立漏检审计、分类生长、归纳反馈
- 每周结构 Agent 读取真实发现日志、所有未关闭缺口和旧候选，重新在外部独立搜索（不只引用 registry；不得沿用已知术语作为唯一关键词），记录审计 run，特别比较新术语、来源、技术边界以及跨域需求。候选事件若没入库走 Agent Upload Issue，不能在结构 PR 中混入叶；可基于不同机构两条独立实证提出 branch，或按 STRUCTURE 的 domain/theme 门槛提出结构，纯新增独立 PR 自主合入。已有节点不移动、不覆盖；不够证据保留 gap，不造结构。
- 周期 Agent 在归纳前做独立外部抽样，形成 discovery run（cadence=audit）；发现尚未入库的证据通过 Agent Upload / gap 反馈，不可写作已证实趋势。报告分别列外部审计样本数、漏检数、已补证、未补证、分母和真实缺口，将外部候选与已核实研究结论分开。周期报告契约保持不变，在 coverage 中记录审计 run 路径与下一次检索任务。不能将样本遗漏率外推行业实际漏检率。
- 新命题仍须 GROWTH.md 正式趋势审核；待覆盖不等于趋势不存在。新增实时/历史证据、候选/新结构、实体/关系分别计数。禁止以实体与关系增长替代发现指标。

## 4. 审计 JSON 契约 v1
```json
{
  "version":1,"agent":"daily-research","cadence":"daily","date":"YYYY-MM-DD",
  "scan_base_sha":"真实开始基线","base_sha":"日志新增PR基线",
  "queries":[{"id":"q1","lane":"open","group":"optical-wan","window_days":30,
    "from":"YYYY-MM-DD","to":"YYYY-MM-DD","query":"实际查询文本","status":"completed",
    "opened_urls":["https://..."],"candidate_ids":["c1"],"notes":"采样范围、交叉核查、搜索限制"}],
  "candidates":[{"id":"c1","title":"真实候选","source_url":"https://...","event_date":"YYYY-MM-DD或空",
    "event_key":"可核实事件键或空","disposition":"published","reason":"具体核实/去重/未核实依据",
    "node_id":"e-...","upload_issue":123,"merge_pr":124,"gap_issue":null,"next_check":""}],
  "limitations":"实际未覆盖区域/工具/索引/历史范围及后续计划"
}
```
daily/manual 必须记录四条路径（2026-12-28 起加 market 共五条；不能调用时如实记 blocked），历史路径须使用 30/90/365 日桶。audit 至少记录 open 和 industry 两条独立路径。每条候选必须被至少一条 query 引用；无候选时 notes 说明结果/限制。published 要求准确 node_id、event_key、源 URL 和日期匹配 verified registry，上传 Issue/PR 与对应 accepted_candidate 回执真实；duplicate 要求已核实 node_id；submitted 要有 upload_issue；held 要有 next_check；gap_issue 如有必须真实。记录发布状态是当时快照，后续通过新的 run 以同源/事件追踪，不能重写旧日志。数字由 guard CLI 按实际记录计算。门禁只验证结构、引用及纯新增，不能证明已真实尝试、来源正确或完全召回；Agent 仍须逐项查证。

`python3 scripts/guards/discovery_guard.py --coverage --as-of YYYY-MM-DD` 输出真实日志样本覆盖、未覆盖（含未曾实际打开的种子域）、历史桶、处置计数及仍未有后续结案候选。首次空日志是零覆盖，不产生虚假历史。单次 pilot 必须用非 MOFN 样本核实全链，并保留实际不能关闭的缺口；MOFN 仅为历史回归测试案例，不是主搜索词。


## 指标补查（TRENDS.md）
每次 daily discovery 先读取 registry `trends.indicator_queue`，从队首起至少处理 3 项（不足则全部）：按其 `collect` 说明与 `watch` 信源实际打开原始页面查找数值（含历史代际/上一期），找到的作为普通证据入库并在 `metrics` 上带 `indicator` 绑定；每项结果写入运行文件 `indicator_checks`（`indicator, outcome: 找到数值|无新数值|来源不可达, opened_urls, candidate_ids, note`）。自 2026-12-27 起缺少该字段的 daily 运行不能通过门禁。查无结果如实记录，不制造数值。

## 市场事实路径与期望核查（2026-12-28 起强制）
技术检索只能回答“做出了什么”，回答不了“期望在升还是在降”。截至 2026-12-25 的 356 条发现查询里，几乎没有一条查退出、推迟、并购、监管或财报，这类事实只能靠人工专项补录。为此，发现面增加第五条路径并接上期望核查队列：

- **market 路径**：daily/manual 运行必须至少有一条 `lane: "market"` 查询，`window_days` 不超过 90（只查增量，不做全量回扫）。按无线、光、网络、安全轮换，查：产品线退出或业务出售、上线或商用推迟、并购与大额融资、监管授权或否决、财报中的订单、承诺与收入。以公司公告、SEC/监管文件、财报原文为准；媒体与分析机构只作线索。结果先与 registry 去重，已有同一事件的不再提交。
- **期望核查**：读取 `registry.trends.expectation_queue`，从队首起至少处理 3 项（不足则全部）。队列由 rebuild 自动生成，内容包括：
  - 已批准且未结案的命题：查是否出现满足成立或推翻判据的新事实；
  - 各类周期报告最新一期中，还没放上期望曲线的项：按 `hype_gap` 写的方向查；
  - 已经定位、但依据距今超过 120 天的项。
- **记录方式**：每项结果写入运行文件 `expectation_checks`，字段为 `item, outcome: 找到事实|无新事实|来源不可达, opened_urls, candidate_ids, note`。找到的事实按 AGENT_API 作为普通证据入库，并在 `candidate_ids` 里关联。
- **门禁**：自 2026-12-28 起，缺 market 路径、缺 `expectation_checks`、或核查数不足的 daily 运行，不能通过门禁。查无结果如实记录，不从媒体热度或记忆推断期望。
- **不能用凑数满足（2027-01-01 起）**：12-28 至 12-30 的运行里，market 路径每次只有一条笼统查询、打开 0–1 页；标为“找到事实”的多是库里已有的实验室研究，同一条旧事实被两次计为找到。因此门禁要求：market 至少 2 条查询、覆盖至少 2 个雷达组，且每条实际运行的查询至少打开 1 页原文；“找到事实”必须关联本次运行发现的候选（published、submitted 或 held），库里已有的同一事件（duplicate）只能记为“无新事实”。期望核查要的是能说明期望升降的市场事实（订单、部署规模、并购、推迟、退出、监管、财报），实验室论文不算。

## 动态信源独立审核
遵循 [SOURCE_RADAR.md](SOURCE_RADAR.md)；实际打开原始来源、同域审查后，由来源发现 Agent 通过独立受保护 source-admission/ PR 纯追加信源与审计。每次 discovery 根据实际覆盖交错轮转，准入不计已访问。


## 独立主干轮转与待发布隔离
每个 discovery 调度槽遵循 SCHEDULER.md 的实时 `growth_plan`，以该主干独立检索、按 lane/window 延续审计；网络安全不得被网络互联事件替代。security 的开放、产业、科研、历史（30/90/365 日）及市场审计均独立记录；旧 network/research 历史记录保留，不迁移或虚构覆盖。未完成原始查询的槽不算覆盖。待发布的已核实候选如阻塞于构建、写锁或预算，使用稳定 ID 和明确前置条件放入同一调度台账的 deferred 队列，不能在新发现槽反复重新核实。其余原始资料、语义去重、指标、期望及完整审计门禁不变。
