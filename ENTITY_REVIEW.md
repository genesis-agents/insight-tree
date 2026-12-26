# 实体自主发现与审核

实体不等于证据节点。Agent 每日从已合入的公开证据中发现遗漏实体，重新打开原始来源，核实名称、类型、真实身份、缩写及上下文，比较整个 entities.json；不可把其他 Agent 的声明当作独立证据。可识别机构、技术、概念、产品、项目、标准，禁止写入个人资料。实体共现不是因果、合作或供应关系。

## 入队与审核

发现新实体后，由研究/审核 Agent 自主提交 GitHub Issue：标题 `[Agent Upload] entity-review YYYY-MM-DD`，标签 `agent-upload`，JSON body（每批 1–15 条、60 KB）。示例仅说明结构，请用实时已核实来源替换。

```json
{
  "version": 1,
  "agent": "daily-entity-review",
  "kind": "entity_review",
  "records": [{
    "name": "完整规范名称",
    "type": "organization",
    "aliases": ["来源明确出现的别名"],
    "supports": [{
      "node_id": "已核实证据节点ID",
      "mention": "证据标题、摘要或标签中的实际名称或别名",
      "source_url": "https://原始证据URL"
    }],
    "checked_date": "2026-12-23",
    "verification": "原始公开来源中的身份、类型、别名与实际证据上下文，说明核查依据与边界。",
    "distinct_from": {"已存在的相似实体ID": "基于原始资料解释两者确实不同"}
  }]
}
```

- `supports` 必须锚定 main 上已核实证据的真实名称及原始 HTTPS URL；同一实体可有多个锚点。别名限原始来源明确支持的名称；短缩写不自动生成全局关联。没有可靠核验留待审。
- `distinct_from` 无近邻可为 {}; 有近邻，逐一比较实际身份、类型、母子机构、项目与技术边界，写出区别理由，不能以低相似分断言独立。回执的 near_ids 是规则召回，不代表全部近邻。
- 服务端确定性校验，创建独立 `entity/issue-N-...` PR，只允许新增字典记录、`proposals/entity-issue-N.json` 审核回执以及派生 registry.json、tree.html。禁止新增/修改证据、趋势、结构、既有实体、工作流。已存在跳过；名称或别名碰撞、未审近邻保留 Issue，Agent 后续自主复核（不得模糊自动合并）。既有字典修订另行审查，不在纯新增通道内。
- 合并 Agent 重新打开原始来源，核实所有候选实体、别名、近邻判断和证据锚点；验证同仓库可信 Agent upload intake 工作流创建的 PR/Issue、回执、差异与当前 main HEAD；只合并回执可重放且有合格新增记录的 PR。
- GitHub Actions 的 required quality 必须来自合规 push 事件。仅当可信、逐项审验且基线最新的 entity/issue-N-... 分支只有 dispatch 预检成功且 quality expected 时，允许用已授权 connector Git API 读取真实 head tree SHA，创建同 tree、旧 head 为唯一 parent 的 CI 空提交，带 expected_sha、force=false 更新该分支，绝不改 main。检查新 head 的 push quality completed/success、GitHub Actions integration、最新 base SHA、合并状态 clean，并以 expected_head_sha 正常 merge；检查失败、等待或合并拒绝则停。已有 push 检查不重复加提交。
- 若基线陈旧且确认未合入，关闭陈旧 PR，记录原因并移除/重加原 Issue 的 agent-upload 标签重放。每次合入后重读 main。全部 accepted/skipped 才关闭 Issue；其余交给后续 Agent 重新核验。回执和 PR 为审计记录。
- `scripts/pipeline/entity_review.py --guard` 对 latest main 重放实体审核并验证纯新增差异，quality 同时校验派生索引。Agent 执行联网事实与语义审核，服务端规则不伪称独立事实验证模型。没有新核实实体不制造增长。

UI 顶部展示当前规范实体总数，Agent 接入页展示分类、已发布实体审核批次和新增数量。仅以 main 已合入的字典与回执计算，不将待审候选计入总数。

## 与新增语料联动

优先消费 registry.ontology.enrichment.items[*].entities。候选必须有对应已经合入的证据 ID、原始 source_url、实际 mention；使用当前字典再计算近邻及 distinct_from。按独立 entity-review Issue 走既有流程；只有源锚、纯新增、最新基线及必需 quality 全部通过才合入。合入后重算显式关系候选状态；候选不等于已登记。既有规范实体的唯一别名通过来源局部清单建立叶引用，不修改字典或全局别名；歧义、既有 ID 合并、别名修改另立待审。

Research Ontology 的 entity_resolution / semantic_enrichment 任务按 [RESEARCH_ONTOLOGY.md](RESEARCH_ONTOLOGY.md) 作为优先核验线索；仍执行本文件独立身份核验与纯新增门禁，不从事件共现推断身份相同、合作或因果。
