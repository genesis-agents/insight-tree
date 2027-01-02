# Insight Tree agent instructions

任务：持续增量构建可审计的研究知识树。任何操作前读取 DISCOVERY.md、GROWTH.md、DEDUP.md、entities.json、TREE.md、registry.json 和当前 Git 状态。自 2027-01-02 起 registry.json、TREE.md、tree.html 是派生文件，不在 main 中：从 `control/derived` 分支（带 `derived-state.json` 的 main_sha）或 https://genesis-agents.github.io/insight-tree/registry.json 读取；本地检出后先运行 `python3 scripts/core/rebuild.py` 生成。

- nodes/ 的 Markdown 是知识源，前置 YAML 使用 JSON 兼容值。
- 新证据通过 AGENT_API.md 的统一 Issue 接口提交，由服务端生成受保护 PR；重大趋势命题与既有结构修改只允许形成候选 PR，未经独立 Agent 审核批准不得合并。每周结构演进 Agent 可按 STRUCTURE.md 自动合入纯新增主题、领域、技术分支，禁止与证据入库混合。
- 每日只处理新出现或之前漏检的公开可验证信息，优先北美无线、光、网络通信；不制造虚假增长。
- 仅在本仓库操作；不写入其他仓库，不改可见性、不添加权限、不处理秘密。
- 使用从当前 main 创建的唯一暂存分支，完成验证后仅通过受保护 PR 合入 main；不直接推送、不强制推送、不覆盖人工改动、不删除已存在节点。重大修正通过独立候选 PR 处理。纯新增结构必须通过 structure/ 分支和专门增量门禁。
- 提交前验证 ID、父子层级、关联与来源唯一性，派生 TREE.md、registry.json 和 tree.html 由 rebuild 在本地与 Pages 生成，不提交到 PR；记录 daily/YYYY-MM-DD.md。必须运行 scripts/tests/test_dedup.py、scripts/core/dedup.py 和 scripts/core/rebuild.py；门禁失败不推进 main。
- 每日先做来源/事件硬匹配，实体归一与语义候选审阅；同一事件补充真正独立的新佐证而不是新建节点；语义不清或实体歧义未解决，记录待审、不发布。
- 证据叶需要完整的核实事实、验证边界、原始来源；有直接技术依据时增加结构化机制图、指标及条件，不编造图片或数值。
- 多 Agent 并发遵循 DEDUP.md：唯一暂存分支、记录 Agent/基线 SHA、统一索引与事件键、合入前重新读取 HEAD；基线失效必须重新去重和生成，不盲目合并。

- 自动 Agent 统一使用 AGENT_API.md 的 Issue/API 入口；不得直接推 main。每日合入仅限服务端生成的普通证据 PR，检查 base SHA、对应 Issue 回执、差异与强制检查；若基线改变，关闭陈旧 PR 后重触发原 Issue。普通证据 PR 在 push quality 通过后由服务端 `intake-finish.yml` 按同样核对自动合并、释放写锁并关闭 Issue；Agent 只负责上传与触发 push quality 的同树提交（AGENT_API.md）。有挂起待审记录的上传保持开放并带 `held-review` 标签，由每日证据 Agent 每次先处理最早的至多 3 个（AGENT_API.md「待审队列」）。

- 每日 Agent 自主发现、复核并维护规范实体，遵循 [ENTITY_REVIEW.md](ENTITY_REVIEW.md)；此独立纯新增通道可自动合入，不涉及证据、结构、趋势或既有字典修改。仅发布核实的公开非个人实体，歧义保持待审。Quality 必须重放回执、验证纯新增与最新 main。

- 每周结构 Agent 遵循 STRUCTURE.md v2 的分级实证、时间跨度、同类比较与批次门禁；每天覆盖已合入的新主干及分支，不制造空壳。周期洞察 Agent 按 [SYNTHESIS.md](SYNTHESIS.md) 自主发布独立只增报告，以验证证据锚定关键趋势、重点线索和跨分支大颗粒研究机会，反哺下一期增长。报告不变更任何正式命题、证据、结构或字典。

- 科研本体按 [ONTOLOGY.md](ONTOLOGY.md) 运行：每日独立发现原始证据明确支持的语义关系，检查知识缺口与公开反馈；纯新增 source_documented 关系单独走 ontology/relations- 分支、最新基线及 required quality，授权 Agent 逐条核查后正常合入。研究判断、矛盾、关系修订和类型演进需独立 Agent 审核。每周结构 Agent 扫描本体类型缺口，周期 Agent 归纳关系覆盖和研究缺口，不伪造使用反馈。不得从共现推导事实。

## 每次生长的语义闭环（强制）

新增证据必须通过 [AGENT_API.md](AGENT_API.md) 的 `ontology_review` 服务端校验；缺失清单、已识别实体遗漏、无解释的零关系、空 insight/research 均不得作为新证据入库。硬重复仍跳过。Agent 逐条打开原始公开来源，独立核实实体身份、事件、方向性关系及边界；自动检查是结构检查，不是事实证明。禁止把共现、导航、相似性当成真实关系。

每日先按 DISCOVERY.md 完成四路发现及历史补全（已可合入证据队列不延误），再处理已发布 registry 的 `ontology.enrichment.items`，包括 legacy_unreviewed、entity_review、ready、type_review、existing_relation_review、manual_review；证据可先作为普通证据合入，候选留在不可丢失的清单，未结案不等于已发布实体/关系。候选新实体沿 ENTITY_REVIEW.md 独立 Issue/PR；实体合入后重新读取 main，源明确的普通关系沿 ONTOLOGY.md 独立 PR；新关系类型、既有关系修改、反证与研究判断独立候选 PR 供独立 Agent 审核。历史证据通过 `ontology/reviews/` 纯新增源核验清单，禁止重写历史叶或伪造补全。所有变更经最新 main、required quality、expected_head_sha，UI 由 rebuild 同步生成。

## 趋势生成与指标演进（强制）
新证据与已批准命题相关时，入库必须写明支持、反证或无关及理由（TRENDS.md 3.1），历史相关证据由趋势角色按 binding_queue 纯追加对照；反证与支持一同显示，命题修订与结案仍需人工审核。
遵照 [TRENDS.md](TRENDS.md)：趋势按“已核实信号 → 自动信号簇 → 候选命题 → 独立 Agent 批准的命题 → 追踪结案”产生。领域名、技术名词只是范围标签，不是趋势；新 trend 节点必须带经独立 Agent 批准的 `proposition`（主体、机制、期限、成立/推翻判据、指标）。周期报告 v3 必须逐条处置新入库证据与待命题化信号簇。数值指标按 `metrics/indicators.json` 目录积累时间序列：证据 `metrics` 可直接绑定指标，合入即成为观测点；每日 discovery 必须处理 `registry.trends.indicator_queue` 并记录 `indicator_checks`（含“无新数值”）。不从二手汇总或记忆填数，研究机构数据库只作线索。提案 Agent 不得自批；正式命题必须引用已合入的独立复核记录。

## UI 生长与数据规模
遵照 [SCALING.md](SCALING.md)：禁止按数据规模增长的全量下拉框、列表 DOM 和本体关系追溯图；必须检索/过滤、分页、按需展开及限制关系扇出。生成页面当前是小型静态快照，不宣称支持 1 亿条；达到迁移检查点前先压测，规划授权后的独立索引查询服务，保持现有受保护数据入库控制面。

关系不得以泛化“采用”回避明确的执行平台和参与研发角色；优先精确谓词，缺失类型则保留候选。既有谓词修订使用 ONTOLOGY.md 的 append-only precision 独立 Agent 审核通道，维护旧 ID、替代 ID 和来源链，修订不计新增。

每日执行强制关系语义契约的角色、状态、原文定位和谓词判据检查，并优先清理 registry.ontology.precision_queue。符合既有事实的 source_documented 关系仅可纯新增 confirmation 独立 PR，latest main + push quality + expected_head_sha；不会增加关系总数。必须独立读源，不能把校验通过当成事实正确。需要纠正谓词和类型继续使用独立 Agent 审核 precision PR。

## Research Ontology（强制）
每次操作先读 [RESEARCH_ONTOLOGY.md](RESEARCH_ONTOLOGY.md) 与当前 main 的 `registry.ontology.research`（若暂未部署则仍执行上述原流程）。按 research.tasks 的实际优先级独立查源核验；经过既有证据、实体、精度、关系、结构、趋势及周期归纳门禁再发布，重新取 main。事件与断言锚点是自动投影而非新事实；不得填造有效期、独立复现或关系。反馈登记/结案走独立受保护 research/feedback- PR，严禁将反馈当事实或把用户对话存入公开库。每日汇报未结案任务、实际解决及原因；每周与周期 Agent 用知识缺口引导研究，不按数量目标制造增长。

当具备本地执行环境时，优先使用 [SCALING.md](SCALING.md) 的 SQLite 只读索引处理检索、任务和关系分页；以最新 main 构建、校验快照哈希；main 更新后重建并重开只读会话。无本地索引时使用原有 registry/MCP，不得把索引候选视为事实或在仓库提交数据库。

## 双循环发现（强制）
依 [DISCOVERY.md](DISCOVERY.md) 先独立开放发现、产业/科研信源扫描、30/90/365 日轮换回溯，随后用现有验证治理机制。每轮实际搜索和候选处置进入独立纯追加 discovery/run- PR；不计为知识增长。周度结构和周期 Agent 独立查外部缺口，保留未核实候选与真实审计，不把候选当事实。不改变原有保护规则及审核权限。


每日发现自 2026-12-28 起须包含 market 检索路径，覆盖退出、推迟、并购、监管和财报，窗口不超过 90 天且与库内去重；同时须处理 `registry.trends.expectation_queue` 至少 3 项，结果记入 `expectation_checks`（见 DISCOVERY.md）。期望曲线定位与命题检验依赖这些每日积累的原始事实，不依赖临时人工专项检索。

## 动态信源独立审核
遵循 [SOURCE_RADAR.md](SOURCE_RADAR.md)；实际打开原始来源、同域审查后，由来源发现 Agent 通过独立受保护 source-admission/ PR 纯追加信源与审计。每次 discovery 根据实际覆盖交错轮转，准入不计已访问。

## 主干均衡生长（强制）
同一个统一调度入口依据 [SCHEDULER.md](SCHEDULER.md) 的 `growth_plan` 选择独立主干及发现路径；不得由 Agent 自行替换为旧游标。新鲜发现由早晚两班 star-digest 每天两次承担；本调度器的四个运行槽（2027-01-02 用户决定）先分给趋势、结构、研判三层轮转，三层都无待做工作时才回落到发现；主题按最近真实尝试时间轮转，低证据密度仅用于首次和同时间顺序。网络安全主干独立进入开放、产业、科研、历史和市场轮换。不能完成真实查询须如实记录 not_attempted，不推进主干水位。已核实但阻塞的关系/候选进入待发布队列，不在独立发现槽重新复核；满足具体前置条件且有独立证明后才通过同一调度的受限 maintenance 角色续作。采集器同时按安全、通信、AI、共享责任域交错扫描已准入域，跨日优先久未尝试。不得增加每日容量、虚构覆盖、证据或正式命题。

## 分线写入互斥（所有通道强制；不改变研究方法和事实审核）

- 2027-01-02 起写锁按互不重叠的写入路径分三条线，由 `write_lease.py` 根据分支前缀自动选择：研判线（`synthesis/`、`trends/` 分支）用 `control/insight-write-research`；发现线（`discovery/`、`source-admission/`、`source-group/`）用 `control/insight-write-discovery`；其余全部（证据、实体、关系、本体、反馈、结构、UI 及维护）为证据线，沿用 `control/insight-write`。同一线内互斥，不同线可并行；服务端证据入库（`intake/issue-` 分支）自成并行线 `control/insight-write-intake`，最多 8 个 Agent 的证据同时处理，合并前服务端在最新 main 的合并结果上重跑硬去重，同一事件不会重复入库。基线只因 main 上本线负责的路径变化而过期（其他线合入不算）。以下规则对每条线各自适用，命令不变。研究调度租约和独立信源采集租约不代替写锁。仅控制分支的独立台账写入可在其各自原有规则下运行，不得直接推送 main。
- 任何直接提案写入前从最新 main 取得基线，确定唯一 owner 和待写分支。用 `python3 scripts/pipeline/write_lease.py acquire --owner <唯一owner> --ref <待写分支> --base <最新main SHA>` 原子准入；无本地 Git 时通过 GitHub 读取控制分支 ref H 与其唯一状态文件，在同一树上生成 acquire() 状态，创建父提交为 H 的提交，以非强制 fast-forward / expected_sha=H 更新控制 ref 并读回确认。失败、忙锁、陈旧基线、未知状态即停止写入并保留断点，不自动重试或过期接管。计入现有限流预算。
- 统一 Issue 入库由可信服务端在候选非空且基线最新时获取租约，之后才能推候选分支、建立 PR；协调 Agent 不先抢占该动态分支的租约。提交 Issue 前确认对应线的锁空闲；若竞争失败，保留原 Issue 等明确授权后的合法槽处理，不反复贴标签，不创建平行 PR。一个 Agent 的多个写入任务必须串行。
- 所有非 main / 非独立 control 分支的 required quality 首先拒绝无租约、分支不符、基线过期及非当前 main 后代的 PR；质量合格不是事实证明。合并前协调方重新核对 lease owner、分支、base、最新 main、准确 PR head、push quality 和适用的人工/独立来源审核，使用 expected_head_sha 进行受保护合并，不绕过规则。
- 仅在确认 PR 已关闭且合并提交可由 main 验证（或未合并关闭并确认该写者终止）后，由持有者执行 `release()`，使用同一控制 ref 的 compare-and-swap 写入并读回。失败或不确定保持租约占用、记录明确断点。禁止自动接管过期租约、强制推送、伪造回执。下一 PR 须重新基于最新 main 取得新租约。此准入互斥不等价于账户级资源隔离；不得承诺绝无429。

### 周期洞察 v4
周期归纳从统一调度的 exact synthesis_plan 执行独立周/月/季闭合期补缺及证据驱动修订；必须按 SYNTHESIS.md 从事件提炼核心矛盾、共性机制、战略判断与可证伪研究布局，明确假设、反证与实验边界。不得覆盖历史报告、空修订、伪造研究深度或把研究假设当已核实事实；无实质变化按调度台账记录审视回执。

## 四层独立增长候选协议
同一统一入口依据 SCHEDULER.md 的 dispatch 分配证据（L1）、结构（L2）、趋势（L3）和战略（L4），不得新增任务、突破配额或降低证据门槛。待命题化、纯增结构、语义、信源与关系精度的日常复核属于 Agent；已批准历史候选不再等人工确认。新增 Agent 自主复核通过的趋势作为研究假设独立追踪，正式批准由独立 Agent 执行，与事实证实及不可逆治理严格区分。所有实际写入遵守既有全部门禁、全局写锁、受保护 PR 与独立回读。
