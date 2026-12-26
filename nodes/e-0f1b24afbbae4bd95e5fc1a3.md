---
event_key: "astera-orion-compute-agnostic-rack-20261012"
title: "Astera Labs 发布 Orion：计算解耦的模块化机架互联参考架构"
parent: "n-scaleup-eth"
source_url: "https://ir.asteralabs.com/news-releases/news-release-details/astera-labs-unveils-orion-compute-agnostic-rack-scale"
event_date: "2026-10-12"
summary: "Orion 参考设计可选择不同 GPU/CPU，基于开放标准的 scale-up fabric 设计每pod最多连接160加速器，配套 COSMOS 管理与遥测。"
source_type: "企业或机构官方发布"
checked_date: "2026-12-24"
source_key: "url:https://ir.asteralabs.com/news-releases/news-release-details/astera-labs-unveils-orion-compute-agnostic-rack-scale"
id: "e-0f1b24afbbae4bd95e5fc1a3"
kind: "evidence"
status: "已核实"
tags: ["Astera Labs", "Orion"]
related: ["ai-compute-memory", "n-scaleout"]
entities: []
updated_at: "2026-12-24"
additional_sources: []
metrics: []
ontology_review: {"entities": [{"key": "astera", "mention": "Astera Labs", "verification": "官方投资人公告明确 Astera Labs 为半导体互联方案厂商和 Orion 发布者。", "candidate": {"name": "Astera Labs", "type": "organization", "aliases": [], "distinct_from": {}}}, {"key": "orion", "mention": "Orion", "verification": "原文明确 Orion 为 compute-agnostic 机架级参考设计。", "candidate": {"name": "Astera Labs Orion", "type": "product", "aliases": ["Orion"], "distinct_from": {}}}], "relations": [{"subject": "astera", "predicate": "develops", "object": "orion", "statement": "Astera Labs 公布自身 Orion 模块化参考架构", "boundary": "设计发布，非量产证明", "verification": "原文 公告首段及 modular rack scale 部分 明确支持该主体、客体、方向及限定技术动作；不是仅凭共现或推断因果。", "semantics": {"subject_role": "developer", "object_role": "product", "mode": "development", "source_locator": "公告首段及 modular rack scale 部分", "predicate_reason": "原文明确记载 Astera Labs 公布自身 Orion 模块化参考架构；按该事件真实语义使用 develops，不把规划、合作共现或性能声明泛化成商用事实。"}}], "trend_candidates": [], "no_relation_reason": ""}
dedup_review: {"decision": "new_event", "matched_ids": [], "rationale": "Canonical source/event unique; no semantic candidates or unresolved aliases in current registry."}
ingestion: {"agent": "daily-research", "issue": 112, "base_sha": "1f0fb5cf6b53bc8f17d5fa54b6a68316fce0764c"}
---

## 核心洞察（研究判断）
开放机架架构可使互联与控制面从特定计算芯片供应商解耦。

## 核实事实
计算托盘、fabric托盘、内存托盘、link board 和compute board 构成可组合参考设计；预计2027Q1合作伙伴提供。

## 验证判据与边界
设计及展示公告，并非160加速器生产验证；预计可用时间未证实出货。

## 研究机会与验证问题
实测异构平台跨节点延迟、内存语义、可替换性、故障隔离和一致性。

## 核实记录
2026-12-24 重新打开原始公开页面，核对发布日期 2026-10-12、发布主体、技术事实和成熟程度；对照当前 registry 进行来源/事件及语义去重。

## 原始来源
https://ir.asteralabs.com/news-releases/news-release-details/astera-labs-unveils-orion-compute-agnostic-rack-scale
