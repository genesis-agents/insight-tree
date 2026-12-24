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

界面优先显示所选报告的核心判断、趋势、研究机会和线索；历史报告选择器默认折叠、按需搜索分页，统计快照与审核记录在内容之后折叠。关键趋势/线索以可点击的证据时间矩阵呈现期前/期内/期后/日期未知及已列反证；跨域机会按证据所属领域画矩阵；源内机制图直接复用已核实叶的 visual 字段，必须保留来源链接和事件日期，不编造跨证据连线。图表按不同已核实 event_key 计数，不能把图表计数当作趋势置信度或独立复现。趋势审核页只把周期关键趋势作为注明观察期的研究判断展示，研究议题目录不得当作已核实趋势；正式趋势升级按 GROWTH.md 的独立人工审核及 trend_assessment 门禁。

每项标题写具体判断而不是关键词；assessment 是研究判断，boundary 明确原始来源与独立验证区别、适用/反证边界；next_check 指向具体实验、资料或可证伪问题。counter_evidence_ids 为空时不意味着没有反证，须明确尚未发现或证据缺口。对比原有判断时记录实际变化及既有节点 ID，正式新增/变更趋势命题仍走原有独立审核通道，不在报告中静默改写。

## 报告契约

在最新 main 上生成 JSON 文件 `synthesis/<cadence>-<period_end>.json`。以下是结构示例（占位值不能直接发布）。stats 由真实 registry 和时间窗口调用 Python 函数 `snapshot_stats(reg, start, end)` 计算；日期不精确的证据计入快照总量，不计入本期精确事件。

```json
{
  "version": 1,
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
    "change": "新兴",
    "assessment": "<机制变化与证据支持>",
    "boundary": "<反证、证据条件和不成立的边界>",
    "next_check": "<下期具体核查/可复现实验>",
    "evidence_ids": ["<verified evidence ID 1>","<verified evidence ID 2>"],
    "counter_evidence_ids": [],
    "related_ids": ["<existing structural/trend/question ID>"]
  }],
  "clues": [],
  "major_topics": []
}
```

cadence 可为 baseline、weekly、monthly、quarterly。三个数组使用同一 ITEM 字段，数量和支撑证据门槛不同，引用真实 ID。禁止复制原文大段文本或编造计量、关系、实验结果。

## 发布与闭环

1. 读取当前 main HEAD、AGENTS.md、GROWTH.md、STRUCTURE.md、DEDUP.md、AGENT_API.md、ENTITY_REVIEW.md、registry.json、entities.json、TREE.md、最近日志/回执/已发布报告/开放队列。对相关节点正文逐项查证，必要时重新打开原始公开来源。事件日期以实际记录为准，不将历史节点更新时间当事件日期。主动发现前期未覆盖主干、证据断层和待验证线索，为下一次 daily/weekly Agent 格式化研究问题。
2. 每份报告单独从最新 main 创建 `synthesis/<cadence>-<period_end>` 唯一暂存分支，只新增一个 JSON 和更新生成的 tree.html，禁止改变任何节点、字典、registry.json、TREE.md、历史报告、工作流、规则。运行 test_dedup、test_intake、test_structure_guard、test_entity_review、test_synthesis_guard、dedup.py、rebuild.py。将报告放入最新基线临时工作区，用真实 HEAD 计算 stats，测试/重建生成文件确定性。
3. 创建独立受保护 PR，标题 `[Synthesis] <cadence> <period_end>`。专用 quality 门禁重算 stats、校验完整时间窗口与引用的已核验证据、核对数量、跨分支、独立事件/URL、文件范围、真实基线。规则校验不能代替 Agent 的事实/机制/语义审视。
4. 逐项独立复核报告全文，确认同仓库分支、最新 main 等于 report.base_sha、PR head 实际 SHA、完整差异，仅允许报告与生成网页；核实同一 head 的 **push** 事件 quality 通过（GitHub Actions integration 15368），mergeable_state=clean 后使用 expected_head_sha 正常 merge。检查失败、拒绝或等待则不绕过；基线陈旧关闭本 Agent 的陈旧 PR 保存历史，从最新 main 重新审视并构建/提交。不得更新 main ref、强推或改变保护规则。不对其他分支添加 CI 空提交。
5. 回读 main 的报告、树网页及质量，核对 Pages 部署（若不能直接打开，诚实说明）。周期洞察页展示真实历史报告、证据链接及 snapshot 数据。报告已入库只是研究判断归纳，不属于新证据或正式趋势状态变更。重要新趋势、已有命题改写和结构迁移仍独立候选人工审议。
6. 每次回报实际时间区间、关键趋势/线索/大颗粒数量、代表判断、证据范围和缺失、后续检索方向、PR/commit/Pages URL。每日 Agent 和每周结构 Agent 读取最新 reports，把可验证问题作为候选检索/分类任务，不重复造叶或部门信息。

## 语义闭环与周期判断

周期 Agent 分开统计已核实事实、正式规范实体/显式关系、待审清单、无直接证据或反证的命题。读取 ontology.enrichment.trend_candidates 和既有趋势队列，逐项核实来源、机制、时序、适用边界和反证；不能把候选、实体共现或导航关系算作趋势已经成立。大颗粒机会以独立事件与关系为依据，研究判断及重大命题变更仍需独立人工审核；报告注明积压和下一周期验证动作。

## Research Ontology 归纳
按 [RESEARCH_ONTOLOGY.md](RESEARCH_ONTOLOGY.md) 读取统一任务、事件、断言与反馈；以独立 evidence/event 而非断言数或反馈数归纳趋势、重点线索和大颗粒研究机会。区别尚待核验、真实研究进展、已解决反馈与未完成任务；不改正式趋势判断或虚构统计。

## 独立漏检审计（强制，不改变报告契约）
先按 [DISCOVERY.md](DISCOVERY.md) 做树外独立抽样和历史缺口复核，发布独立 discovery audit run。coverage 字段须区分真实查询样本、漏检样本、未关闭缺口及已入库事实；将未核实线索通过受保护 Agent Upload / Ontology Feedback 入口交给每日或结构 Agent。正式周期判断仍仅锚定 main 已核实证据；不把样本遗漏率或未入库候选当行业总体统计。
