---
source_type: "厂商官方新闻稿（Ericsson）"
source_url: "https://www.ericsson.com/en/press-releases/2/2026/ericsson-and-kddi-to-boost-5g-performance-with-ai-ready-world-first-wideband-massive-mimo-radio"
title: "Ericsson 向 KDDI 交付 AIR 3267 宽带 Massive MIMO 射频：600 MHz 瞬时带宽单机三载波"
checked_date: "2026-12-22"
parent: "w-mimo"
event_date: "2026-12-21"
event_key: "ericsson-air-3267-kddi-delivery-20261221"
summary: "Ericsson 开始向日本 KDDI 交付 AIR 3267 宽带 Massive MIMO 射频，支持最高 600 MHz 瞬时带宽，单台 13 kg 设备同时支持 KDDI 的 3.5/3.7/4.0 GHz 三个 5G 载波（合计 240 MHz），商用部署计划 2027 年一季度开始。"
source_key: "url:https://ericsson.com/en/press-releases/2/2026/ericsson-and-kddi-to-boost-5g-performance-with-ai-ready-world-first-wideband-massive-mimo-radio"
id: "e-85f3e7bc5ced21cf21b4c4b3"
kind: "evidence"
status: "已核实"
tags: ["Massive MIMO", "宽带射频", "AIR 3267", "KDDI"]
related: []
entities: ["org-ericsson"]
updated_at: "2026-12-22"
additional_sources: []
metrics: [{"label": "瞬时带宽", "value": "最高 600 MHz", "context": "Ericsson 官方稿对 AIR 3267 的规格宣称；KDDI 三载波合计利用 240 MHz，商用部署计划 2027 年 Q1"}]
dedup_review: {"decision": "new_event", "matched_ids": ["e-d779c48c530416b328988429"], "rationale": "近邻分别为 Nokia/Airtel Africa 赞比亚双频 FDD Massive MIMO 现网试验与 Ericsson 3GPP 6G 架构进展披露；本条是 Ericsson AIR 3267 向 KDDI 的交付与三载波单机整合，主体、产品、机制与事件均独立。"}
ingestion: {"agent": "star-digest", "issue": 26, "base_sha": "53cb73063628b7b246cedb774d1ec2083db0e080"}
---

## 核心洞察（研究判断）
中频多载波向单台宽带射频整合，把站址约束从射频数量转到瞬时带宽与散热，神经网络加速器随射频下沉成为 AI 功能的硬件落点。

## 核实事实
Ericsson 官方稿（2026-12-21）称：AIR 3267 已开始向 KDDI 交付，商用部署计划 2027 年 Q1，2027 年 3 月先用于横滨大型户外活动，其后扩展至车站与商业区；射频支持最高 600 MHz 瞬时带宽，单机支持 3.5、3.7、4.0 GHz 三载波、合计利用 240 MHz 频谱，重量 13 kg；基于 3 nm Ericsson Silicon 并含神经网络加速器，支持时钟门控、Eco-mode Massive MIMO 睡眠与增强深度睡眠；先进波束赋形与接收信号处理面向拥挤场景。全球首款同类为厂商宣称并带脚注限定。

## 验证判据与边界
日本部署事件，作为宽带射频整合的对比证据入树，标注非北美；容量、能效与体验改善为厂商定性宣称，本文无现网实测数据；商用效果待 2027 年部署后验证。

## 研究机会与验证问题
2027 年 KDDI 商用后核查单站容量、功耗与睡眠模式收益的现网数据，并与北美中频多载波整合路线对比。

## 核实记录
2026-12-22 打开 Ericsson 官方原文核对发布日期、600 MHz/240 MHz/13 kg、三载波频点与 2027 Q1 部署计划；与 registry 现有 Massive MIMO 证据比对，主体与事件独立。厂商宣称与独立验证已区分。

## 原始来源
https://www.ericsson.com/en/press-releases/2/2026/ericsson-and-kddi-to-boost-5g-performance-with-ai-ready-world-first-wideband-massive-mimo-radio
