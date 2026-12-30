# 每周结构演进 Agent · 纯增量协议 v2

任务是让树长出新主干，不为了增长而增长。每次读取实际 main、AGENTS.md、GROWTH.md、DEDUP.md、registry.json、TREE.md、entities.json、近期 daily 和 proposals、开放 PR。对比既有主题、领域、分支和实体别名；检索过去 7 天公开的一手资料，必要时回溯 90 天验证持续性。当前重点通信、AI 基础设施、计算架构及有证据的邻接技术；不把所有新闻强行挂到通信，也不因为一个产品发布就创造一个主题。

## 判定与权限

- **theme（二层）**：root 的直接子节点，现有二层无法合理容纳，有清晰独立研究问题，且至少规划两个有证据支撑、非同义的三级领域。
- **domain（三级）**：theme 子节点；**branch（技术分支）**：domain 子节点。必须有稳定定义、边界、与已有近邻相比的差异和可长期跟踪的研究问题。
- 分级准入：技术分支至少 2 个不同事件/原始 URL、领域至少 3 个且实际事件日期跨度至少 7 天、主干主题至少 4 个且跨度至少 14 天。每个节点均需来自至少 2 个不同机构及不同原始信源域名的独立公开一手资料（论文、官方技术文档、标准、正式专利或可复现实验），记录真实事件日期、稳定事件键、确切 URL、标题、机构和直接支持的事实；不同网页描述同一事件只计一次。日期未知、独立性不成立或仅有参数更新则留线索，不制造分类。对现有证据仅用 related 引用，不复制、不移动叶节点。新增结构的 status 固定为“结构”，不是证实结论。
- 主干至少同批包含两个有实证支撑的非同义领域；每个新领域至少同批含一个具体技术分支。每批最多 1 个 theme、2 个 domain、4 个 branch。宁可零增长，不建没有研究问题的空壳。
- 先明确候选与已有节点/实体/开放提案的语义重合、上位下位、跨域边界，只有确实不同才继续。v2 提案的 compared 对全部同父同类节点（含本批新节点）以及其他语义近邻记录逐项差异，不能用低相似分当作独立性证明。相同或重叠候选跳过；歧义或材料不足的只记录在任务报告，不写主树。
- 自动权限**仅**允许新增 theme/domain/branch Markdown、单个结构提案 JSON 与生成的 TREE.md、registry.json、tree.html。任何既有节点的内容、父节点、实体字典、状态、路径都不可改动，不创建 evidence、trend、question，不修改配置、规则、工作流。新趋势、既有判断修订、合并/迁移/删除和其他结构重构仍需独立人工审议。
- 证据仍经 AGENT_API.md 的 Issue 接口独立提交。结构合入后可用既有 daily-research 处理队列的能力为新主题提交真实新证据；不得把待核实资料变成叶节点或重复提交。

## 提案和 PR

从最新 main 创建同仓库独立 `structure/YYYY-MM-DD-<slug>` 分支，新增标准前置字段的 nodes/*.md，节点使用稳定 ASCII ID。每次只处理一组小而清晰、相关的增量。新增节点用现有证据 ID（如有）填 related，并注明链接不是相互支持所有结论。写入 `proposals/structure-YYYY-MM-DD-<slug>.json`：

```json
{
  "version": 2,
  "agent": "weekly-structure",
  "base_sha": "<实际 main HEAD>",
  "date": "YYYY-MM-DD",
  "title": "<结构演进标题>",
  "nodes": [
    {
      "id": "<新增节点 ID>",
      "parent": "<真实父节点 ID>",
      "kind": "branch",
      "definition": "<长期研究范围>",
      "why_new": "<独立性和持续性，和已有相似节点逐项比较>",
      "boundaries": "<不包含的相邻范围、证据边界>",
      "research_questions": ["<可验证研究问题>"],
      "compared": {"<同父同类及其他近邻ID>": "<具体区别、边界和为什么不是同类>"},
      "sources": [
        {"url": "https://<原始来源>", "title": "<原始标题>", "organization": "<来源机构>", "fact": "<原始来源支持的事实>", "event_date": "YYYY-MM-DD", "event_key": "<稳定的实际事件键>"},
        {"url": "https://<另一个独立原始来源>", "title": "<原始标题>", "organization": "<不同机构>", "fact": "<原始来源支持的事实>", "event_date": "YYYY-MM-DD", "event_key": "<另一个不同事件键>"}
      ]
    }
  ]
}
```

示例仅为字段契约，不能直接提交。已有 v1 历史提案保留，今后新 PR 仅接收 v2。若新增 theme，应在同批包含至少两个 domain，各新增 domain 至少一个 branch，按分级事件数量/时间跨度规则提供来源。无任何近邻的 compared 可以为空对象。各节点 Markdown 的 summary 等必需字段符合 GROWTH.md，正文清楚描述定义、边界和研究问题。提案保留原始事实、类别判断、边界，不填写未经证实的指标。

本地执行 `python3 scripts/tests/test_dedup.py`、`python3 scripts/tests/test_intake.py`、`python3 scripts/core/dedup.py`、`python3 scripts/core/rebuild.py` 和 `python3 scripts/tests/test_structure_guard.py`。验证生成文件可独立重建；如无法执行必需检查，不发布。提交到独立分支并以 `[Structure Evolution]` 标题创建 PR；在描述中列出提案、新节点、来源、语义重复核验及边界。GitHub quality 对 structure/ 分支执行专门的纯新增校验，从 main 校验真实 base、文件范围、新增层级及提案源记录。合入前再次读取主分支 HEAD、PR head、完整 diff、push 触发的 quality（GitHub Actions app 15368）成功且 mergeable_state=clean；base 变化则保留陈旧 PR 记录，基于最新 main 重做语义比较和构建；绝不盲目合并。只有合格纯新增结构才通过带 expected_head_sha 的受保护 PR 合入，无需独立 Agent 审核。严禁直接写 main、强推、修改分支保护、绕过门禁。未成功合入的 PR 保留队列，报告实际状态。合入后确认 main 包含新增节点和提案、Pages 发布成功并可打开结构演进记录；无法检查时说明。没有合格新节点则没有结构 PR，报告本次审视发现与理由。

站内趋势审核页展示尚未合入的结构 PR 和 main 中已发布的结构演进提案。自动记录不是独立 Agent 批准，也不是技术结论。

每周在全部主干之间检查分类空白、低证据密度与孤立分支。重要但未达门槛的线索纳入 [SYNTHESIS.md](SYNTHESIS.md) 的周期洞察，不为之创建空节点。已合入结构由每日 Agent 纳入持续证据覆盖，从最近主干向深处生长；有必要的跨分支证据通过 related 连接，不迁移、不复制旧叶。

## 语义驱动的结构演进

结构 Agent 读取 ontology.enrichment 的 pending 和 legacy_unreviewed、正式语义关系与历史证据，识别重复机制、缺口及新主题候选。候选名称/共现/证据数量不直接成为新分支；不同事件、机制差异、持续性、独立证据、结构去重与演进理由均须核验。依既有结构提案门槛和独立 PR 流程执行；不为消除语义待审而移动历史节点或自动改写既有命题。

## Research Ontology 接续
每周按 [RESEARCH_ONTOLOGY.md](RESEARCH_ONTOLOGY.md) 的实际任务、事件与反馈核验结果发现真实分类缺口；跨域任务聚集仅作为研究线索，不自动证明需新增结构或关系类型。已具证据的纯新增结构仍走本文独立门禁，历史变化独立 Agent 审核。

## 生长可见性

每次结构合入后，树视图按实际 PR 合入日标记近 7 个多伦多日历日的新增主题、领域与技术分支，折叠的祖先显示新增后代数；每日增长提供该期间结构树路径、PR 溯源、分支证据增长分布；周期报告按自身区间回看实际合入结构。候选、更新日期和未核对出版日期不标 NEW。规范及大规模查询边界见 [SCALING.md](SCALING.md)。

## 开放发现接口
强制读取 [DISCOVERY.md](DISCOVERY.md)、实际 discovery/runs 和未结案缺口；每周从需求、产业部署和科学机制三个视角在树外独立检索，记录 audit run；根据源带来的机制比较验证候选，不能只沿现有分类或名称搜索。对于漏检历史事件，依原统一 Issue 入口独立提交；新增结构仍严格纯增量、独立信源及最新 main/quality 门禁，不把审计日志或证据混入结构 PR。

## 独立 L2 生长槽
纯新增结构仍由 Agent 自主审核，无需用户逐条确认。统一调度以实际各主干证据集合及结构指纹分配独立审视，使用现有证据中反复出现却未独立覆盖的机制、来源缺口、真实聚类推导候选；对同父所有近邻逐项比较并按本文件原有独立机构/事件/原始来源门槛复核。稳定的已覆盖或证据缺口回执不得因日期变化重查；出现新证据或已发布结构变化才重新进入相应审视。无合格新分支必须记录原因及具体解阻条件，而不是静默零增长。已有节点迁移/改写仍保持原治理。
