---
event_date: "2026-11-17"
checked_date: "2026-12-26"
parent: "n-kvdn"
source_url: "https://investor.wedbush.com/wedbush/article/bizwire-2026-11-17-hammerspace-unveils-the-data-system-for-the-ai-era"
title: "Hammerspace 发布 Data System：以 Tier 0 把集群内服务器本地 NVMe 汇成共享 KV 缓存存储，OFP 存储 2027 年上半年出货"
source_type: "公司新闻稿（Business Wire 分发）"
summary: "Hammerspace 于 2026-11-17 发布 Data System：其 KV 缓存存储用 Tier 0 把集群内服务器本地 NVMe 统一成共享的高性能上下文存储；OFP 存储系统现可报价，2027 年上半年出货，公司称每机架单元写吞吐 390 GB/s。"
event_key: "hammerspace-data-system-kv-cache-tier0-20261117"
source_key: "url:https://investor.wedbush.com/wedbush/article/bizwire-2026-11-17-hammerspace-unveils-the-data-system-for-the-ai-era"
id: "e-bb4d7efd13eaab2b6cf6b50d"
kind: "evidence"
status: "已核实"
tags: ["Hammerspace", "KV Cache", "存储", "Tier 0", "KVDN"]
related: ["n-kv2"]
entities: ["tech-kv-cache", "tech-kvdn"]
updated_at: "2026-12-26"
additional_sources: []
metrics: []
ontology_review: {"entities": [{"key": "hs", "mention": "Hammerspace", "verification": "新闻稿发布方为 Hammerspace，为数据存储软件公司。", "candidate": {"name": "Hammerspace", "type": "organization", "aliases": [], "distinct_from": {}}}, {"key": "kvdn", "mention": "KVDN", "verification": "产品把集群内 KV 缓存汇成共享上下文存储，属于推理状态在集群内分发与共享的 KV 分发网络范畴，与既有 KVDN 概念一致。", "canonical_id": "tech-kvdn"}, {"key": "kv", "mention": "KV Cache", "verification": "新闻稿所述 KV cache storage 即推理 KV 缓存存储，与既有 KV Cache 概念一致。", "canonical_id": "tech-kv-cache"}], "relations": [], "trend_candidates": [], "no_relation_reason": "原文为产品发布，说明产品提供 KV 缓存存储能力；已登记谓词中“实现”需要可核对的机制细节，新闻稿仅为功能描述，且产品尚未出货，因此不建立方向性关系。"}
dedup_review: {"decision": "new_event", "matched_ids": [], "rationale": "Canonical source/event unique; no semantic candidates or unresolved aliases in current registry."}
ingestion: {"agent": "daily-research", "issue": 210, "base_sha": "0e9c7b846251c09c845930640288f92db5f65937"}
---

## 核心洞察（研究判断）
研究判断：KV 缓存分层开始以商用存储产品形态出现并给出出货时间，推理状态网络从研究原型进入产品化，期望在升温。

## 核实事实
新闻稿原文："KV cache storage uses Tier 0 to unify server-local NVMe across a cluster into shared, high-performance context storage"；"The Hammerspace OFP storage system is available to quote now and will ship in the first half of 2027."；"390 GB/sec write throughput per rack unit"。

## 验证判据与边界
390 GB/s 为 OFP 闪存系统每机架单元写吞吐的厂商口径，并非 KV 缓存端到端性能；产品尚未出货，无客户部署数据。

## 研究机会与验证问题
可验证问题：2027 年上半年是否如期出货？在推理框架中的接入方式与端到端首 token 时延数据？

## 核实记录
2026-12-26 打开 Business Wire 分发的新闻稿全文（Wedbush 投资者页面转载，Business Wire 来源行），核对日期、KV 缓存机制与出货时间；registry 中无此事件。

## 原始来源
https://investor.wedbush.com/wedbush/article/bizwire-2026-11-17-hammerspace-unveils-the-data-system-for-the-ai-era
