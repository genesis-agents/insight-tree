# 每周结构演进 Agent · 纯增量协议

任务是让树长出新主干，不为了增长而增长。每次读取实际 main、AGENTS.md、GROWTH.md、DEDUP.md、registry.json、TREE.md、entities.json、近期 daily 和 proposals、开放 PR。对比既有主题、领域、分支和实体别名；检索过去 7 天公开的一手资料，必要时回溯 90 天验证持续性。当前重点通信、AI 基础设施、计算架构及有证据的邻接技术；不把所有新闻强行挂到通信，也不因为一个产品发布就创造一个主题。

## 判定与权限

- **theme（二层）**：root 的直接子节点，现有二层无法合理容纳，有清晰独立研究问题，且至少规划两个有证据支撑、非同义的三级领域。
- **domain（三级）**：theme 子节点；**branch（技术分支）**：domain 子节点。必须有稳定定义、边界、与已有近邻相比的差异和可长期跟踪的研究问题。
- 每个新增节点至少引用两个来自不同组织、不同原始信源域名的独立公开一手来源（论文、官方技术文档、标准、正式专利或可复现实验），保留确切 URL、标题、组织、直接支持的事实。不能用二手报道/同一新闻稿转载充数。对现有证据仅用 related 引用，不复制、不移动叶节点。新增结构的 status 固定为“结构”，不是证实结论。
- 先明确候选与已有节点/实体/开放提案的语义重合、上位下位、跨域边界，只有确实不同才继续。相同或重叠候选跳过；歧义或材料不足的只记录在任务报告，不写主树。
- 自动权限**仅**允许新增 theme/domain/branch Markdown、单个结构提案 JSON 与生成的 TREE.md、registry.json、tree.html。任何既有节点的内容、父节点、实体字典、状态、路径都不可改动，不创建 evidence、trend、question，不修改配置、规则、工作流。新趋势、既有判断修订、合并/迁移/删除和其他结构重构仍需独立人工审议。
- 证据仍经 AGENT_API.md 的 Issue 接口独立提交。结构合入后可用既有 daily-research 处理队列的能力为新主题提交真实新证据；不得把待核实资料变成叶节点或重复提交。

## 提案和 PR

从最新 main 创建同仓库独立 `structure/YYYY-MM-DD-<slug>` 分支，新增标准前置字段的 nodes/*.md，节点使用稳定 ASCII ID。每次只处理一组小而清晰、相关的增量。新增节点用现有证据 ID（如有）填 related，并注明链接不是相互支持所有结论。写入 `proposals/structure-YYYY-MM-DD-<slug>.json`：

```json
{
  "version": 1,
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
      "sources": [
        {"url": "https://<原始来源>", "title": "<原始标题>", "organization": "<来源机构>", "fact": "<原始来源支持的事实>"},
        {"url": "https://<另一个独立原始来源>", "title": "<原始标题>", "organization": "<不同机构>", "fact": "<原始来源支持的事实>"}
      ]
    }
  ]
}
```

示例仅为字段契约，不能直接提交。若新增 theme，应在同批包含至少两个 domain。各节点 Markdown 的 summary 等必需字段符合 GROWTH.md，正文清楚描述定义、边界和研究问题。提案保留原始事实、类别判断、边界，不填写未经证实的指标。

本地执行 `python3 scripts/test_dedup.py`、`python3 scripts/test_intake.py`、`python3 scripts/dedup.py`、`python3 scripts/rebuild.py` 和 `python3 scripts/test_structure_guard.py`。验证生成文件可独立重建；如无法执行必需检查，不发布。提交到独立分支并以 `[Structure Evolution]` 标题创建 PR；在描述中列出提案、新节点、来源、语义重复核验及边界。GitHub quality 对 structure/ 分支执行专门的纯新增校验，从 main 校验真实 base、文件范围、新增层级及提案源记录。合入前再次读取主分支 HEAD、PR head、完整 diff、push 触发的 quality（GitHub Actions app 15368）成功且 mergeable_state=clean；base 变化则保留陈旧 PR 记录，基于最新 main 重做语义比较和构建；绝不盲目合并。只有合格纯新增结构才通过带 expected_head_sha 的受保护 PR 合入，无需人工审核。严禁直接写 main、强推、修改分支保护、绕过门禁。未成功合入的 PR 保留队列，报告实际状态。合入后确认 main 包含新增节点和提案、Pages 发布成功并可打开结构演进记录；无法检查时说明。没有合格新节点则没有结构 PR，报告本次审视发现与理由。

站内趋势审核页展示尚未合入的结构 PR 和 main 中已发布的结构演进提案。自动记录不是人工批准，也不是技术结论。
