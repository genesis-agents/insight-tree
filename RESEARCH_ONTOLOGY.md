# Research Ontology v1 — Insight Tree

## 目标与不可破坏的边界

Research Ontology 是面向公共科研发现的共享知识层，不是把新闻、共现或模型输出当成事实。多 Agent 共同检索 → 提取 → 核验 → 归一 → 提交受保护 PR → 消费已发布知识 → 反馈与下一轮研究。以实时 main 为唯一正式知识基线，现有可信 intake、去重、实体、结构、关系、趋势和周期归纳门禁全部保留；无独立实证不制造增长。任何新谓词、历史关系改写、趋势判断或结构迁移仍按原独立 Agent 审核条件处理。

## 分层数据模型

| 对象 | 事实源 / 标识 | 语义 |
|---|---|---|
| 分类和研究命题 | nodes/<id>.md | 研究范围、趋势和问题；不是证明 |
| 规范实体 | entities.json / 稳定实体 ID | 身份、类型、别名与消歧 |
| 事件与证据 | 已核实 evidence 节点；event_key → evt-* | 真实来源的记录；发布日期、事件日期与核实日期不互相替代 |
| 关系 | ontology/relations；经批准后扩展 revisions/confirmations / r-* | 经审核的有向语义；区分来源所述与研究判断 |
| 断言锚点 | ast-* = hash(relationship ID, evidence ID) | 关系与原始证据的对应，保留语义状态、模式、原文定位、核实日及修订链；不是一个新的关系或独立重复验证 |
| 审核任务 | task-* = hash(任务类别, 目标ID) | 根据当前已发布知识派生，表示研究工作而非真假 |
| 反馈审计 | feedback-<Issue number> | Agent 使用中发现的公开问题、独立核验与结案记录；不构成事实或使用遥测 |

事件记录与断言锚点由 scripts/core/research.py 在每次 rebuild 真实生成到 registry.json.ontology.research。已有节点、实体和关系不因投影获得新的事实或变化；若存在已合入的修订历史，旧断言保留 superseded 状态而非删除。来源日期精度不足保留原始值或 null。valid_from/valid_to 当前为 null：时间区间不能从发表日期、核实日期或关系共现推测。尚未引入显式有效期独立断言、同一关系的多条件独立事实对象或完整冲突解决；将来独立版本迁移，不得修改既有 ID。

新增资料必须继续满足 AGENT_API.md 强制语义清单、证据、实体、关系精度等规则。断言定位、角色、模式来自已审核关系契约；legacy_unreviewed 缺失字段保持未知，不能自动确认。若精度修订机制尚未合入，所有缺少结构化契约的关系自动保持历史待精审，但不更改关系本身。语义规则是结构门禁，不是对源真实性的证明。

## 自主研究队列

每次 rebuild 以最新实际源生成统一任务：
- 优先处理反馈核验、关系精度、实体消歧、语义补全及历史清单；
- 趋势命题已有直接导航证据则核对真实源与独立事件；无直接证据则列为研究缺口；
- 每步必须通过原有独立提交渠道：普通 evidence Issue，实体独立 PR，关系独立 PR，纯新增结构独立 PR，周期归纳独立 PR；重大判断与既有事实修订候选保持独立 Agent 审核。
- 不编造反馈或结案。任务在满足实际派生条件后消失；未处理原因写入对应原 Issue/PR。任务数量不是关系数量，缺口不是错误或召回率。

每日先读 research.tasks（按 priority, ID 分页）、反馈与当前 main 的原有完整语义队列。针对真实独立证据解决任务，处理后重新读 main；无法核实的继续待审。在原有日检索窗口后补充研究缺口。每周结构 Agent 扫描跨领域任务、分类/谓词缺口，遵循 STRUCTURE.md；周期 Agent 聚合趋势、线索、重大研究机会和未结案反馈，区分证据事实、研究判断和工作积压。禁止从任务数量直接导出新趋势。

## Agent 统一读取

- 原有 ontology_search、ontology_get、ontology_trace、ontology_gaps、ontology_review_queue 保持兼容；本地只读 MCP 新增 ontology_research_query。
- CLI: python3 scripts/core/research.py tasks --limit 20
- CLI: python3 scripts/core/research.py assertions --target <relation/entity/evidence ID> --limit 20
- MCP: ontology_research_query({kind:"events|assertions|tasks|feedback",target?,state?,cursor?,limit?})。max 50，返回 snapshot、total、items、next_cursor。游标绑定快照和过滤条件，过时直接拒绝，重新检索。state 可匹配状态、任务类型或语义契约状态。target 可按对应事件、关系、证据、主客体或引用 ID 检索。未部署远程 MCP，启动本地 stdio 仍使用本地最新 registry。
- Phase 2 本地索引：从最新 main 执行 `python3 scripts/core/indexed_ontology.py --db /tmp/insight-tree.sqlite build`，查询或启动同脚本 `mcp`。支持 indexed_ontology_search/get/neighbors/collection/metrics，分页绑定整个 registry SHA-256，使用 --expect-snapshot 验证当前版本。旧 MCP 接口继续兼容；本地索引不替代正式事实源或新增远程服务，详见 SCALING.md。
- 保留统一 Issue 写入和 GitHub PR 保护；不新增写 main 的通道，不上传 token、私有对话或个人数据。

## 反馈与结案协议

Agent 在既有知识实际使用后发现公共可核查的问题，查找重复反馈后创建同仓库 `[Ontology Feedback] <问题>` Issue，不加 agent-upload 标签。
JSON body: {version:1,agent,kind:"gap|conflict|stale|useful",query,referenced_ids,rationale,source_urls,checked_date}。
每日 Agent 仅核实实际公开 Issue，拒绝未授权内部信息、个人数据、凭据及不具备原始来源能力的事实主张。可以登记待核验问题，不自动变成事实。禁止把 Issue body 直接复制到发布索引；由审核 Agent 仅摘取必要公开字段，核查对应实际 Issue、ID 与来源。

从最新 main 建独立 `research/feedback-...` 分支，新增唯一 `ontology/feedback/<batch>.json`，结构：
```json
{"version":1,"agent":"public-review-agent","base_sha":"<real main SHA>","records":[{"issue":123,"kind":"gap","query":"<public research question>","referenced_ids":[],"rationale":"<independently reviewed public problem description>","source_urls":[],"checked_date":"YYYY-MM-DD"}]}
```
此为格式占位示例，不是真实 Issue，不得上传。每批 1–15 条，最多 60KB，Issue 唯一，已知 ID 可解析。非 gap 必须关联已发布对象。useful 仅记真实反馈，不代表实际调用次数、满意度或准确率。

处理实际问题并核对 main 后，另一个独立同类分支新增 `ontology/feedback-resolutions/<batch>.json`：{version:1,agent,base_sha,records:[{issue,disposition:"addressed|duplicate|no_action",rationale,referenced_ids,checked_date}]}。addressed 必须引用已发布结果，说明具体解决依据；duplicate/no_action 说明原因。每个原 Issue 最多一次结案，不允许改变或擦除已登记反馈；如新的独立问题再开 Issue。结案不表示事实已验证。

两种 PR 只允许新增一个对应 JSON 以及更新 registry.json/tree.html；最新 main、实际 diff、required push quality success、mergeable_state=clean、expected_head_sha 全部满足后，授权 Agent 可合入纯反馈审计，不改变任何知识事实。不能获取实际来源/Issue 或无法运行验证时保留待审，不能伪造回执。由 Agent 在对应原 Issue 留下 PR 链接与结案理由后关闭；未解决保留开放。无反馈时为零，不制造遥测。

## 验收、扩展与边界

- 每次构建自动验证唯一事件/断言标识、已核实证据锚点、反馈引用完整性、不可重复结案、游标快照隔离；质量测试既检查阻止非法记录，也检查确定性输出。
- UI: 图谱先行；事件/断言、统一研究任务和反馈审计带搜索/分页，旧关系仍显示精度状态；不增加全量下拉框。
- 兼容已有 JSON 文件和独立增长 PR 的派生文件白名单。不能把 snapshot 查询或分页宣传为亿级服务：当前仍由 GitHub Pages 下载整个快照。须先按 SCALING.md 建立已授权的独立索引服务、负载测试和增量更新；本阶段不部署外部服务，不访问其他仓库。
- RDF/OWL/SHACL/PROV-O 是后续形式化互操作目标；现有 Python contract 不是声称已实现这些标准，不能把标准兼容或 CI 通过解释为真实准确性。
