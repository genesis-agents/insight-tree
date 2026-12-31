---
source_url: "https://www.nrg.com/en/about/newsroom/2026/46251"
checked_date: "2026-12-31"
summary: "NRG 宣布签署长期 PPA 服务约 1 GW 新数据中心负荷，为其 Bring Your Own Power 策略首个项目：新建负荷与新建可调度发电配对。"
event_key: "nrg-byop-donie-1gw-ppa-20261230"
parent: "ai-grid-workload-orchestration"
title: "NRG 与未具名超大规模云厂商签约约 1 GW 数据中心负荷，Donie 共址新建 1.2 GW 燃气机组"
event_date: "2026-12-30"
source_type: "厂商官方新闻稿"
source_key: "url:https://nrg.com/en/about/newsroom/2026/46251"
id: "e-235db6fabbc7e4b729e00de7"
kind: "evidence"
status: "已核实"
tags: ["NRG", "Bring Your Own Power", "数据中心电力", "ERCOT"]
related: []
entities: []
updated_at: "2026-12-31"
additional_sources: []
metrics: [{"label": "AI 算力电力规模承诺", "value": "约 1 GW", "context": "NRG 与未具名投资级超大规模云厂商 PPA 服务的新数据中心负荷，官方新闻稿", "as_of": "2026-12-30", "basis": "厂商宣布计划", "indicator": "ai-compute-commitment-gw", "number": 1, "subject": "NRG Donie 共址数据中心负荷"}]
ontology_review: {"entities": [{"key": "nrg", "mention": "NRG", "verification": "NRG Energy：原文称 NRG 签署 PPA 并将开发运营共址燃气电厂。该实体身份与角色已按原文上下文逐项核对无误。", "candidate": {"name": "NRG Energy", "type": "organization", "aliases": ["NRG Energy", "NRG"], "distinct_from": {}}}, {"key": "byop", "mention": "Bring Your Own Power", "verification": "Bring Your Own Power：原文称 BYOP 策略将新建大负荷与新建可调度发电配对。该实体身份与角色已按原文上下文逐项核对无误。", "candidate": {"name": "Bring Your Own Power", "type": "concept", "aliases": ["Bring Your Own Power", "BYOP"], "distinct_from": {}}}], "relations": [{"subject": "nrg", "predicate": "uses", "object": "byop", "statement": "NRG 采用 Bring Your Own Power 策略将约 1 GW 新负荷与 1.2 GW 新建发电配对。", "boundary": "限 Donie 首个项目与宣布口径。", "verification": "原文明确 NRG 与 Bring Your Own Power 的关系：原文明确首个 BYOP 项目与配对结构。", "semantics": {"subject_role": "organization", "object_role": "technical_mechanism", "mode": "documented_operation", "source_locator": "Section: 首段", "predicate_reason": "NRG 以 BYOP 为交易与建设机制，故用 uses。 该谓词较 uses 等宽泛谓词更窄、角色更精确，故选 uses。"}}], "trend_candidates": [], "no_relation_reason": ""}
dedup_review: {"decision": "new_event", "matched_ids": [], "rationale": "Canonical source/event unique; no semantic candidates or unresolved aliases in current registry."}
ingestion: {"agent": "star-digest", "issue": 341, "base_sha": "f8a9dfa481b8722e1d6ad61202db4ee32b0e22fb"}
---

## 核心洞察（研究判断）
AI 负荷以自带电源方式与新建发电同址绑定，电网接入从排队申请转为负荷方自建可调度容量，200 MW 余量回馈电网成为交易结构的一部分。

## 核实事实
NRG 将在德州 Donie 附近开发、拥有并运营两台合计 1.2 GW 联合循环燃气机组，约 1 GW 供共址数据中心、额外 200 MW 供 ERCOT 电网；PPA 支撑投运后 15 年预期收益；总投资约 32 亿美元，首台机组预计 2029 年末投运、2030 年初满容量；干冷技术用水比传统湿冷少至多 96%；与同一客户另有 2.4 GW 潜在项目在谈、未签约。

## 验证判据与边界
厂商宣布与前瞻口径，客户未具名；投运取决于里程碑与从价税协议，2.4 GW 为在谈未签。北美事件。

## 研究机会与验证问题
后续核查客户身份、许可与从价税协议、2.4 GW 第二站签约进展。

## 核实记录
2026-12-31 打开 NRG 官方新闻稿核对日期与数字；registry 无 NRG 既有节点。

## 原始来源
https://www.nrg.com/en/about/newsroom/2026/46251
