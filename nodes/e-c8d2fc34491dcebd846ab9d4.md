---
event_key: "gsma-canada-mobile-economy-5g-sa-traffic-20261126"
title: "GSMA：加拿大 5G 覆盖逾 94% 人口，但独立组网流量占比不足 9%，美国为 32%"
checked_date: "2026-12-26"
parent: "w-core"
source_url: "https://www.gsma.com/solutions-and-impact/connectivity-for-good/public-policy/canadas-digital-future-requires-a-step-up-in-mobile-investment/"
summary: "GSMA 2026-11-26 发布 Mobile Economy Canada 2026 相关分析：加拿大 5G 覆盖逾 94% 人口、占连接近 63%，但 5G standalone 流量占比不足 9%，美国为 32%；加拿大数据中心容量约 1.4 GW，美国逾 40 GW；加拿大已指配中频频谱约 960 MHz，北美 2035–2040 年需 2.1–2.9 GHz 中频。"
source_type: "行业组织官方发布（GSMA，Mobile Economy Canada 2026）"
event_date: "2026-11-26"
source_key: "url:https://gsma.com/solutions-and-impact/connectivity-for-good/public-policy/canadas-digital-future-requires-a-step-up-in-mobile-investment"
id: "e-c8d2fc34491dcebd846ab9d4"
kind: "evidence"
status: "已核实"
tags: ["GSMA", "Canada", "5G standalone", "Mobile Economy Canada 2026", "spectrum"]
related: ["wireless"]
entities: []
updated_at: "2026-12-26"
additional_sources: []
metrics: [{"label": "加拿大 5G standalone 流量占比", "value": "不足 9%", "context": "GSMA Intelligence 口径，2026 年报告；美国为 32%"}, {"label": "加拿大数据中心容量", "value": "约 1.4 GW", "context": "GSMA 报告口径；美国逾 40 GW"}]
ontology_review: {"entities": [{"key": "gsma", "mention": "GSMA", "verification": "页面为 GSMA 官方发布，GSMA Intelligence 为其研究部门，报告主体明确。", "candidate": {"name": "GSMA", "type": "organization", "aliases": ["GSMA Intelligence"], "distinct_from": {}}}, {"key": "sa", "mention": "5G standalone", "verification": "原文明确 5G standalone 支持网络切片与高级企业和 AI 服务，为独立组网形态。", "candidate": {"name": "5G Standalone", "type": "technology", "aliases": ["5G SA", "5G独立组网"], "distinct_from": {}}}], "relations": [{"subject": "gsma", "predicate": "publishes", "object": "sa", "statement": "GSMA 发布 Mobile Economy Canada 2026 分析，量化加拿大 5G standalone 流量占比不足 9%。", "boundary": "限该报告口径与 2026 年数据，非逐网实测。", "verification": "2026-12-26 打开 GSMA 官方页面，标题、发布日期与正文数字逐项核对一致。", "semantics": {"subject_role": "organization", "object_role": "technical_mechanism", "mode": "publication", "source_locator": "正文 Why network investment matters 与 performance 段", "predicate_reason": "原文为 GSMA 正式发布的研究分析，故用 publishes 而非 develops 或共现。"}}], "trend_candidates": [], "no_relation_reason": ""}
dedup_review: {"decision": "new_event", "matched_ids": [], "rationale": "Canonical source/event unique; no semantic candidates or unresolved aliases in current registry."}
ingestion: {"agent": "star-digest", "issue": 222, "base_sha": "64da537d6c7c17a737eba6496d2b5b8a78d656dd"}
---

## 核心洞察（研究判断）
北美 5G 的约束已从覆盖转向 standalone 能力与频谱/投资回报，加拿大与美国的 SA 流量差是可追踪的部署分化信号。

## 核实事实
GSMA Intelligence 5G Connectivity Index 中加拿大综合第 21、美国第 6，加拿大 5G 体验第 34；5G standalone 支持网络切片与高级企业/AI 服务；加拿大运营商零售价两年降约四分之一，多家资本开支指引下调 10%–30%；频谱成本占加拿大运营商收入比由 2019 年 4% 升至逾 7%。

## 验证判据与边界
GSMA Intelligence 报告口径，非运营商逐网实测；standalone 占比为流量口径，与连接数/覆盖口径不可混用；2035–2040 频谱需求为预测。

## 研究机会与验证问题
后续核查加拿大运营商 SA 流量占比与中频指配是否在 2027 年报告中收窄差距。

## 核实记录
2026-12-26 打开 GSMA 官方页面逐项核对发布日期（2026-11-26）、94%/63%/<9%/32%/1.4 GW/960 MHz 等数字与上下文。

## 原始来源
https://www.gsma.com/solutions-and-impact/connectivity-for-good/public-policy/canadas-digital-future-requires-a-step-up-in-mobile-investment/
