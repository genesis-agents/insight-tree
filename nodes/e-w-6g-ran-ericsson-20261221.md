---
id: "e-w-6g-ran-ericsson-20261221"
parent: "w-arch"
kind: "evidence"
title: "Ericsson 披露 3GPP 6G RAN 架构进展"
status: "已核实"
tags: ["6G", "RAN", "3GPP", "ISAC", "O-RAN"]
related: ["w-ai-ran", "w-air"]
source_key: "url:https://www.ericsson.com/en/blog/2026/12/inside-the-6g-ran-architecture-what-carries-over-from-5g-and-whats-new"
source_url: "https://www.ericsson.com/en/blog/2026/12/inside-the-6g-ran-architecture-what-carries-over-from-5g-and-whats-new"
source_type: "厂商官方技术博客"
event_date: "2026-12-21"
checked_date: "2026-12-22"
updated_at: "2026-12-22"
summary: "Ericsson 官方博客称 3GPP 6G RAN 研究预计 2027 年第二季度收官，6G 基站 aNB 保持与 5G gNB 相同的逻辑结构，原生引入 AI/ML 数据采集、集成感知（ISAC）与 O-RAN 低层分割前传。"
event_key: "ericsson-3gpp-6g-ran-architecture-blog-20261221"
entities: ["org-ericsson", "org-3gpp", "tech-ran", "tech-isac"]
visual: {"layout": "grid", "title": "6G RAN：继承结构与新增能力", "items": [{"title": "结构连续性", "description": "官方博客描述 aNB 沿用与 5G gNB 相同的逻辑结构"}, {"title": "AI/ML 数据采集", "description": "原生引入 AI/ML 数据采集相关能力"}, {"title": "ISAC", "description": "集成感知能力"}, {"title": "低层分割前传", "description": "引入 O-RAN 低层分割前传相关设计"}], "caption": "依据 Ericsson 博客归纳；这是对研究进展及方向的描述，不是冻结标准或最终产品验收。"}
metrics: [{"label": "研究收官预期", "value": "2027 Q2", "context": "Ericsson 官方博客对 3GPP 6G RAN 研究进度的预期，并非已完成里程碑"}]
additional_sources: []
dedup_review: {"decision": "baseline_reviewed", "matched_ids": [], "rationale": "对既有节点检查了规范化信源及事件标识，未发现硬重复；保留原有证据与历史。"}
---

# Ericsson 披露 3GPP 6G RAN 架构进展

## 核心洞察（研究判断）

6G 的新增能力未必要求系统架构全面推倒重来；AI/ML 数据采集、ISAC 与开放低层分割如何进入现有逻辑框架，是关键的系统工程问题。

## 核实事实

Ericsson 官方博客（2026-12-21 发布）称：3GPP 6G RAN 研究预计 2027 年第二季度收官；6G 基站 aNB 保持与 5G gNB 相同的逻辑结构，运营商可在现有站点与频谱上渐进引入 6G，并以 multi-RAT spectrum sharing 让 5G/6G 共享载波；原生 AI/ML 数据采集框架、集成感知（ISAC）与 O-RAN 低层分割前传从设计之初纳入。

## 验证判据与边界

已核实的是 Ericsson 对 3GPP 研究方向的公开披露本身；6G 规范尚未冻结，aNB 结构、ISAC 与 AI/ML 框架的最终标准化形态以 3GPP 后续版本为准，不能由此推定商用时间与性能指标。

## 原始来源

- [Ericsson 披露 3GPP 6G RAN 架构进展](https://www.ericsson.com/en/blog/2026/12/inside-the-6g-ran-architecture-what-carries-over-from-5g-and-whats-new)
- 来源日期：2026-12-21
- 核实日期：2026-12-22

## 父节点

- [无线网络架构](w-arch.md)

## 关联节点

- [AI-RAN 与 RAN 计算融合](w-ai-ran.md)
- [6G 空口与物理层](w-air.md)

## 研究机会与验证问题

跟踪 3GPP 实际规范冻结节点；验证数据采集开销、通感资源复用和开放前传对实时性的影响。
