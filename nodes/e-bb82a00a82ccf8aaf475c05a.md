---
checked_date: "2026-12-28"
summary: "UALink Consortium 宣布批准新一轮 UALink 规范：Common Specification 2.0 引入 In-Network Compute，200G Data Link and Physical Layers Specification 2.0 从 Common 中拆分，另有 Manageability 1.0 与 Chiplet 1.0，后者与 UCIe 3.0 完全兼容。"
parent: "n-scaleup"
event_key: "ualink-consortium-four-specifications-20260407"
source_url: "https://www.businesswire.com/news/home/20260407620696/en/Ultra-Accelerator-Link-UALink-Consortium-Publishes-Four-Specifications-Defining-In-Network-Compute-Chiplets-Manageability-and-200G-Performance"
title: "UALink 联盟发布四项规范：Common 2.0 与 200G DL/PL 2.0 等"
event_date: "2026-04-07"
source_type: "标准组织官方新闻稿（Business Wire）"
source_key: "url:https://businesswire.com/news/home/20260407620696/en/Ultra-Accelerator-Link-UALink-Consortium-Publishes-Four-Specifications-Defining-In-Network-Compute-Chiplets-Manageability-and-200G-Performance"
id: "e-bb82a00a82ccf8aaf475c05a"
kind: "evidence"
status: "已核实"
tags: ["UALink", "UALink Consortium", "200G"]
related: []
entities: ["org-dfea28ea0ac3566c", "tech-ualink"]
updated_at: "2026-12-28"
additional_sources: []
metrics: [{"label": "UALink单通道速率", "value": "200G（200 Gb/s）", "context": "UALink 200G DL/PL Specification 2.0 规范标称值，2026-04-07 发布", "basis": "标准规定", "indicator": "scaleup-lane-rate", "number": 200, "subject": "UALink 200G DL/PL 2.0 单通道速率"}]
ontology_review: {"entities": [{"key": "consortium", "mention": "UALink Consortium", "verification": "原文称 UALink Consortium 为开发开放 scale-up 互联的标准组织。", "canonical_id": "org-dfea28ea0ac3566c"}, {"key": "ualink", "mention": "UALink", "verification": "原文以 UALink 指加速器间 scale-up 互联标准。", "canonical_id": "tech-ualink"}], "relations": [{"subject": "consortium", "predicate": "publishes", "object": "ualink", "statement": "UALink Consortium 发布 UALink Common 2.0 与 200G DL/PL 2.0 等四项规范。", "boundary": "限 2026-04-07 宣布批准的四项规范。", "verification": "原文首段明确联盟宣布批准新一轮 UALink 规范，2026-12-28 打开原文核对四项清单。", "semantics": {"subject_role": "organization", "object_role": "technical_mechanism", "mode": "publication", "source_locator": "新闻稿首段与规范清单", "predicate_reason": "原文明确标准组织发布规范，属于确切发布关系，故用 publishes。"}}], "trend_candidates": [], "no_relation_reason": ""}
dedup_review: {"decision": "new_event", "matched_ids": ["e-8bff4427c697046b8f0d201b", "e-n-uec-11-20261012"], "rationale": "近邻为 UALink 200G 1.0（2025-04-08）与 UEC 1.1 规范发布；本条为 2026-04-07 UALink Common 2.0、200G DL/PL 2.0、Manageability 1.0、Chiplet 1.0 四项新规范，版本与事件均独立。"}
ingestion: {"agent": "star-digest", "issue": 273, "base_sha": "8f6e26ead804fb4e1f745febf07022d5e4c61d1c"}
---

## 核心洞察（研究判断）
开放 scale-up 标准进入网内计算与芯粒集成阶段，物理层拆分加速速率迭代。

## 核实事实
200G DL/PL 拆分使物理层速率演进不必改动其他规范；Manageability 引入 gNMI、YANG、SAI、Redfish 等标准协议与 API；规范可公开下载。

## 验证判据与边界
标准组织公告口径；200G 为规范标称单通道速率，非产品实测。历史事件，本班指标核查时回溯发现。

## 研究机会与验证问题
后续核查 UALink 2.0 硅片与交换产品出货，及与以太网 scale-up 路线的选型对照。

## 核实记录
2026-12-28 经 UALink 联盟官网打开 Business Wire 原文核对四项规范与日期；registry 无该发布节点。

## 原始来源
https://www.businesswire.com/news/home/20260407620696/en/Ultra-Accelerator-Link-UALink-Consortium-Publishes-Four-Specifications-Defining-In-Network-Compute-Chiplets-Manageability-and-200G-Performance
