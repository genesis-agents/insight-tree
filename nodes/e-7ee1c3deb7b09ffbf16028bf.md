---
checked_date: "2027-01-01"
source_type: "运营商官方发布（AT&T）"
title: "AT&T 达成 Open RAN 目标：70% 无线流量走开放平台，Ericsson 与 Nokia 供 600 MHz 射频"
event_date: "2026-12-16"
parent: "w-arch"
source_url: "https://about.att.com/story/2026/att-achieves-open-ran-goal.html"
summary: "AT&T 宣布达成 2023 年 12 月设定的 Open RAN 目标：70% 无线网络流量已流经开放能力平台；1Finity 射频在 Ericsson Intelligent Automation Platform 上达到商用可用，Ericsson 与 Nokia 将共同供应新的 600 MHz 射频，AT&T 无线流量自 2023 年以来翻倍、近三年年增近 30%。"
event_key: "att-open-ran-70-percent-traffic-20261216"
source_key: "url:https://about.att.com/story/2026/att-achieves-open-ran-goal.html"
id: "e-7ee1c3deb7b09ffbf16028bf"
kind: "evidence"
status: "已核实"
tags: ["AT&T", "Open RAN", "Ericsson", "Nokia", "1Finity", "600 MHz"]
related: []
entities: ["org-2ab6d53e717a0e0d", "org-ericsson", "org-f745a15153c4dacf", "tech-ran"]
updated_at: "2027-01-01"
additional_sources: []
metrics: [{"label": "开放平台无线流量占比", "value": "70%", "context": "AT&T 官方 2026-12-16 自报，统计口径未公开"}]
proposition_review: [{"id": "w-ai-ran-cpu", "stance": "无关", "rationale": "AT&T 70% 流量走开放平台是 Open RAN 架构里程碑，未披露 CPU 原生或 GPU 型 AI-RAN 的站点规模商用部署，不触及命题成立或推翻的规模判据，故为无关。"}]
ontology_review: {"entities": [{"key": "att", "mention": "AT&T", "verification": "原文发布方为 AT&T，宣布其无线网络 Open RAN 目标达成，机构身份与运营商角色明确。", "canonical_id": "org-f745a15153c4dacf"}, {"key": "ericsson", "mention": "Ericsson", "verification": "原文载明 AT&T 与 Ericsson 2023 年 12 月战略合作及 Ericsson Intelligent Automation Platform，机构身份明确。", "canonical_id": "org-ericsson"}, {"key": "nokia", "mention": "Nokia", "verification": "原文载明 Nokia 与 Ericsson 共同供应新的 600 MHz 射频，为射频供应商角色。", "canonical_id": "org-2ab6d53e717a0e0d"}, {"key": "openran", "mention": "Open RAN", "verification": "原文以 Open RAN 指开放接口、多供应商的无线接入网架构，70% 流量目标即以此计。", "candidate": {"name": "Open Radio Access Network", "type": "technology", "aliases": ["Open RAN"], "distinct_from": {}}}, {"key": "onefinity", "mention": "1Finity", "verification": "原文载明 1Finity 射频在 Ericsson 开放平台上达到商用可用，为第三方射频供应商。", "candidate": {"name": "1Finity", "type": "organization", "aliases": ["1Finity"], "distinct_from": {}}}, {"key": "ran", "mention": "RAN", "verification": "标题 Open RAN 中的 RAN 即无线接入网，与已登记 Radio Access Network 概念一致。", "canonical_id": "tech-ran"}], "relations": [{"subject": "att", "predicate": "uses", "object": "openran", "statement": "AT&T 已有 70% 无线流量流经开放能力平台，Open RAN 架构进入生产承载。", "boundary": "限 AT&T 自报流量口径，开放能力不等于全部接口开放互通。", "verification": "原文 At-a-glance 与 What's new 两节明确 70% 流量流经 open-capable platforms 并达成 2023 年目标。", "semantics": {"subject_role": "organization", "object_role": "technical_mechanism", "mode": "production", "source_locator": "At-a-glance 与 What's new 节", "predicate_reason": "原文证明运营商在生产网络中实际采用开放架构承载流量，故用 uses 而非计划或共现关系。"}}], "trend_candidates": [], "no_relation_reason": ""}
dedup_review: {"decision": "new_event", "matched_ids": ["e-a4de66cea520476845100b4b", "e-a9a6713cd732cce12f852ab2", "e-dbaf909ea5fcbad7450a9d72", "e-fff172352e9764356a52954a", "e-w-6g-ran-ericsson-20261221"], "rationale": "近邻为 T-Mobile AI-RAN 商用站点、Ericsson 6G RAN 架构、Ericsson AI RAN 6 万站点、Orange Spain 试验与 SoftBank AI-RAN 试验计划；本条为 AT&T 2026-12-16 宣布 70% 流量走开放平台及双供应商 600 MHz 射频，运营商、事件与日期均不同，是独立事件。"}
ingestion: {"agent": "star-digest", "issue": 407, "base_sha": "11b556a90191d76f81dc9387dea0970a2ee19b09"}
---

## 核心洞察（研究判断）
北美最大运营商之一把开放接口从试点推进到承载七成流量的生产基线，多供应商射频进入同一频段采购，Open RAN 的竞争点从可互通转向规模运维与供应商替换成本。

## 核实事实
原文载明：70% 无线流量流经 open-capable platforms；1Finity radios reaching General Availability with the open Ericsson Intelligent Automation Platform，EdgeIQ rApp 做 fronthaul 性能集中可见；Ericsson 与 Nokia both supply new 600 MHz radios；同时推进 NTIA 资助的 Open RAN 技术。

## 验证判据与边界
AT&T 官方自报口径，开放能力平台不等于全部接口已开放互通；600 MHz 射频的采购量、价格与部署时间表未披露；流量占比的统计口径未公开。

## 研究机会与验证问题
后续核查 Nokia 射频与 Ericsson 基带跨厂商互通的实际部署站点、600 MHz 层开通时间，以及开放平台流量占比的后续披露口径。

## 核实记录
2027-01-01 打开 AT&T 官方原文核对发布日期 2026-12-16、70% 数字、1Finity 商用可用与双供应商 600 MHz 射频；registry 无该事件既有节点，Ericsson 60,000 站点为不同事件。

## 原始来源
https://about.att.com/story/2026/att-achieves-open-ran-goal.html
