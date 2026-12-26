---
event_date: "2026-11-12"
checked_date: "2026-12-26"
parent: "n-fabric"
source_url: "https://investor.cisco.com/news/news-details/2026/CISCO-REPORTS-FIRST-QUARTER-EARNINGS/default.aspx"
title: "Cisco 2027 财年第一季度营收 185 亿美元同比增长 24%，将来自超大规模云厂商的 AI 基础设施收入预期上调至 90 亿美元"
source_type: "公司财报新闻稿（投资者关系网站）"
summary: "Cisco 于 2026-11-12 公布 2027 财年第一季度（截至 2026-10-24）业绩：营收 185 亿美元创纪录，同比增长 24%，网络产品增长 43%；公司将来自超大规模云厂商的 2027 财年 AI 基础设施收入预期上调至 90 亿美元，为 2026 财年的两倍以上；CEO 称处于多年网络超级周期的早期。"
event_key: "cisco-fy2027-q1-results-20261112"
source_key: "url:https://investor.cisco.com/news/news-details/2026/CISCO-REPORTS-FIRST-QUARTER-EARNINGS/default.aspx"
id: "e-c2eabddef42b1a401de8bc44"
kind: "evidence"
status: "已核实"
tags: ["Cisco", "财报", "AI 网络"]
related: ["n-scaleout"]
entities: []
updated_at: "2026-12-26"
additional_sources: []
metrics: [{"label": "FY27 Q1 营收", "value": "185 亿美元（同比 +24%）", "context": "Cisco 财报新闻稿"}, {"label": "FY27 超大规模云 AI 基础设施收入预期", "value": "90 亿美元", "context": "Cisco 财报新闻稿"}]
ontology_review: {"entities": [{"key": "csco", "mention": "Cisco", "verification": "新闻稿由 Cisco Systems 发布，陈述其自身业绩与预期。", "candidate": {"name": "Cisco Systems", "type": "organization", "aliases": ["Cisco"], "distinct_from": {}}}], "relations": [], "trend_candidates": [], "no_relation_reason": "原文为财报新闻稿，陈述公司自身收入、指引与产品公告；已登记谓词没有“营收/指引”类关系，产品公告也未说明研发或部署对象，不建立方向性关系。"}
dedup_review: {"decision": "new_event", "matched_ids": [], "rationale": "Canonical source/event unique; no semantic candidates or unresolved aliases in current registry."}
ingestion: {"agent": "daily-research", "issue": 210, "base_sha": "0e9c7b846251c09c845930640288f92db5f65937"}
---

## 核心洞察（研究判断）
研究判断：AI 网络需求从专业厂商扩散到传统网络巨头，主要厂商把超大规模云 AI 订单作为增长主线并上调预期，市场期望仍在上升。

## 核实事实
新闻稿原文："Record revenue of $18.5 billion, up 24% year over year"；"Networking up 43%"；"Raised expectation for AI infrastructure revenue from hyperscalers to $9B in FY27, more than double the total for FY26"；"We are in the very early stages of a multi-year networking supercycle"。

## 验证判据与边界
90 亿美元为管理层预期而非已实现收入；新闻稿未按交换、光模块或芯片拆分 AI 基础设施收入。

## 研究机会与验证问题
可验证问题：90 亿美元中交换、光学与芯片各占多少？后续季度是否兑现或下调？

## 核实记录
2026-12-26 打开 Cisco 投资者关系网站财报新闻稿，逐字核对营收、增速、AI 基础设施预期与 CEO 表述；registry 中无此事件。

## 原始来源
https://investor.cisco.com/news/news-details/2026/CISCO-REPORTS-FIRST-QUARTER-EARNINGS/default.aspx
