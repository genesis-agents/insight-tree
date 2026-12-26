---
title: "T-Mobile 在商用网络少数站点以 AI-RAN 承载真实用户流量：Nokia 构建、NVIDIA Aerial RAN Computer 驱动"
source_type: "运营商官方新闻室博客"
checked_date: "2026-12-25"
source_url: "https://www.t-mobile.com/news/network/t-mobile-brings-ai-ran-to-life-on-its-commercial-network"
event_key: "t-mobile-ai-ran-live-commercial-traffic-20261203"
parent: "w-ai-ran-cpu"
summary: "T-Mobile RAN 工程高级副总裁 Grant Castle 2026-12-03 在 NVIDIA GTC DC 宣布：与 Nokia 合作，T-Mobile 已在商用网络上用 NVIDIA Aerial RAN Computer 驱动的 AI-RAN 承载真实用户流量，先从少数站点开始评估规模化条件。此前与 Nokia、NVIDIA 的单站友好用户试验中，AI 信道估计使上行频谱效率最高提升 15%。"
event_date: "2026-12-03"
source_key: "url:https://t-mobile.com/news/network/t-mobile-brings-ai-ran-to-life-on-its-commercial-network"
id: "e-dbaf909ea5fcbad7450a9d72"
kind: "evidence"
status: "已核实"
tags: ["T-Mobile", "AI-RAN", "Nokia", "NVIDIA", "Ericsson", "Aerial RAN Computer", "信道估计", "频谱效率", "RAN"]
related: ["w-arch"]
entities: ["org-1a99ed672ed4cbae", "org-2ab6d53e717a0e0d", "org-ericsson", "org-nvidia", "tech-airan", "tech-ran"]
updated_at: "2026-12-25"
additional_sources: []
metrics: [{"label": "上行频谱效率", "value": "最高 +15%", "context": "Nokia/NVIDIA 单站友好用户试验，AI 信道估计"}, {"label": "AI 链路自适应", "value": "约 +10% 频谱效率，下行吞吐最高 +15%", "context": "Ericsson 试验"}, {"label": "AI 波束赋形", "value": "约 +12% 频谱效率，忙时吞吐 +16%", "context": "试验数据"}]
ontology_review: {"entities": [{"key": "tmo", "mention": "T-Mobile", "verification": "原文为 T-Mobile 新闻室博客，T-Mobile 为在自有商用网络部署 AI-RAN 的运营商。", "canonical_id": "org-1a99ed672ed4cbae"}, {"key": "nokia", "mention": "Nokia", "verification": "原文 Working with Nokia，Nokia 为构建该 AI-RAN 方案的合作设备商。", "canonical_id": "org-2ab6d53e717a0e0d"}, {"key": "nvidia", "mention": "NVIDIA", "verification": "原文明确 AI-RAN powered by NVIDIA's Aerial RAN Computer，NVIDIA 提供加速计算平台。", "canonical_id": "org-nvidia"}, {"key": "ericsson", "mention": "Ericsson", "verification": "原文明确与 Ericsson 进行 AI 链路自适应与波束赋形试验，属另一条 AI-RAN 路线。", "canonical_id": "org-ericsson"}, {"key": "airan", "mention": "AI-RAN", "verification": "原文主题即 AI-RAN technology，在无线接入网中引入 AI 与加速计算。", "canonical_id": "tech-airan"}, {"key": "arc", "mention": "Aerial RAN Computer", "verification": "原文明确 NVIDIA's Aerial RAN Computer 为驱动商用站点 AI-RAN 的计算平台。", "candidate": {"name": "NVIDIA Aerial RAN Computer", "type": "product", "aliases": ["Aerial RAN Computer"], "distinct_from": {"product-49b4afa39d63d770": "NVIDIA AI Aerial 是软件平台品牌；本候选是原文所称承载 RAN 与 AI 负载的 Aerial RAN Computer 硬件计算平台，二者对象不同。"}}}, {"key": "ran", "mention": "RAN", "canonical_id": "tech-ran", "verification": "原文讨论的 AI-RAN 即在无线接入网（RAN）中引入 AI，RAN 指运营商蜂窝无线接入网本身。"}], "relations": [{"subject": "tmo", "predicate": "uses", "object": "airan", "statement": "T-Mobile 在其商用网络少数站点采用 AI-RAN 承载真实用户流量。", "boundary": "限少数站点，未披露数量与商用性能结果。", "verification": "原文 T-Mobile is now carrying real customer traffic on our live commercial network with AI-RAN technology ... starting with a handful of sites。", "semantics": {"subject_role": "organization", "object_role": "technical_mechanism", "mode": "production", "source_locator": "T-Mobile 新闻室博客第二段", "predicate_reason": "运营商在明确限定的商用站点中采用该技术承载流量，没有更精确的运行平台或研发参与关系可表达主体与技术之间的联系。"}}], "trend_candidates": [], "no_relation_reason": ""}
dedup_review: {"decision": "new_event", "matched_ids": ["e-acde3a753a27125fd5da21cc", "e-o-cpo-nvidia-20250318", "e-w-6g-ran-ericsson-20261221", "e-w-air", "e-w-air-alliance"], "rationale": "逐项比对：e-w-air 是 SoftBank 于 2025-10 在 NVIDIA 园区的室外试验，运营商、地点与阶段均不同；e-w-air-alliance 为 AI-RAN Alliance 方向说明而非部署事件；e-w-6g-ran-ericsson-20261221 为 Ericsson 6G RAN 架构披露；e-acde3a… 为 Northeastern 开源原型。本条为 T-Mobile 2026-12-03 在美国商用网络少数站点承载真实用户流量，主体、事件、时间与阶段均独立。 e-o-cpo-nvidia-20250318 为 NVIDIA 硅光 CPO 交换机发布，属光互联领域，与本条无关。"}
ingestion: {"agent": "daily-research", "issue": 168, "base_sha": "e16a53c231bffe0fb28ed857b0d680b28c64455d"}
---

## 核心洞察（研究判断）
研究判断：AI-RAN 在北美从单站试验进入承载真实用户流量的商用站点阶段，下一步关键是公开商用条件下的频谱效率、能耗与每站经济性，而不是实验室增益。

## 核实事实
原文：Working with Nokia, T-Mobile is now carrying real customer traffic on our live commercial network with AI-RAN technology, powered by NVIDIA's Aerial RAN Computer. We are starting with a handful of sites。与 Nokia、NVIDIA 的初始试验在单站、友好用户流量下进行，AI 驱动信道估计使上行频谱效率最高提升 15%，属 GPU 加速、基于机器学习的 L1 优化。另与 Ericsson 的 AI 链路自适应试验约 10% 频谱效率增益、下行吞吐最高提升 15%；AI 波束赋形试验约 12% 频谱效率与 16% 忙时吞吐提升。Nokia 预计先进 AI 模型可能使下行频谱效率翻倍（预测）。

## 验证判据与边界
运营商自述；“少数站点”未给出数量与位置，商用流量下的性能结果尚未公布；15% 上行增益来自单站友好用户试验，Ericsson 结果为另一路线的试验数据；下行翻倍为 Nokia 预测，不作为事实。

## 研究机会与验证问题
可验证问题：商用站点上 GPU 加速 L1 信道估计的上行增益是否保持单站试验的 15%？与 Ericsson 基于现有基带的 AI 链路自适应相比，每比特能耗与站点成本差异如何？

## 核实记录
2026-12-25 用浏览器打开 T-Mobile 新闻室原文，核对作者、日期 December 03, 2026、GTC DC 场合、站点规模表述与全部百分比及其试验条件；与 registry 比对未见 T-Mobile AI-RAN 商用流量条目，为独立事件。

## 原始来源
https://www.t-mobile.com/news/network/t-mobile-brings-ai-ran-to-life-on-its-commercial-network
