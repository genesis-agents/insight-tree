---
parent: "ai-operator-compiler"
checked_date: "2026-12-30"
event_key: "zerolattice-95b-rtx5090-20261229"
source_type: "预印本论文（arXiv）"
summary: "ZeroLattice 独立 C++20/CUDA 引擎以混合精度压缩、2-bit 稀疏 KV 与 NVMe 分层把 95.2B 模型整体留在 32GB 显存内，零权重主机卸载，2M token 上下文驻留。"
title: "ZeroLattice 在单张 32GB RTX 5090 上运行 95.2B 模型：2M 上下文、解码 320–333 token/s"
event_date: "2026-12-29"
source_url: "https://arxiv.org/abs/2612.47041"
source_key: "url:https://arxiv.org/abs/2612.47041"
id: "e-f78c7784cc5d8bcff6ffb950"
kind: "evidence"
status: "已核实"
tags: ["ZeroLattice", "RTX 5090", "KV Cache", "长上下文推理", "NVIDIA GeForce RTX 5090"]
related: []
entities: ["org-nvidia", "product-61f052e1a60214dd", "tech-decode", "tech-kv-cache"]
updated_at: "2026-12-30"
additional_sources: []
metrics: [{"label": "解码速度", "value": "320–333 token/s", "context": "单张 32GB RTX 5090、420W 锁定、原厂频率，论文自报"}]
ontology_review: {"entities": [{"key": "zerolattice", "mention": "ZeroLattice", "verification": "原文称 ZeroLattice 为独立 C++20 与 CUDA 推理引擎。该实体身份与角色已按原文上下文逐项核对无误。", "candidate": {"name": "ZeroLattice", "type": "project", "aliases": ["ZeroLattice"], "distinct_from": {}}}, {"key": "rtx5090", "mention": "NVIDIA GeForce RTX 5090", "verification": "原文称整模型留在 32GB RTX 5090 显存内，规范名称为 NVIDIA GeForce RTX 5090。", "canonical_id": "product-61f052e1a60214dd"}, {"key": "kvcache", "mention": "KV Cache", "verification": "原文称采用 2-bit 稀疏 KV 压缩并以 NVMe 分层支撑。该实体身份与角色已按原文上下文逐项核对无误。", "canonical_id": "tech-kv-cache"}, {"key": "decode", "mention": "解码", "verification": "原文标题与摘要给出解码速度 320-333 token/s，解码为生成阶段。该实体身份与角色已按原文上下文逐项核对无误。", "canonical_id": "tech-decode"}, {"key": "nvidia", "mention": "NVIDIA", "verification": "原文硬件为 NVIDIA GeForce RTX 5090，NVIDIA 为该显卡厂商，身份已按原文核对。", "canonical_id": "org-nvidia"}], "relations": [{"subject": "zerolattice", "predicate": "runs_on", "object": "rtx5090", "statement": "ZeroLattice 引擎在单张 32GB RTX 5090 上运行 95.2B 模型并实测解码速度。", "boundary": "限原文单卡、420W 锁定与该模型配置。", "verification": "原文摘要明确给出单张 32GB RTX 5090 硬件、显存占用与实测解码速度，运行平台无歧义。", "semantics": {"subject_role": "software", "object_role": "compute_platform", "mode": "experiment", "source_locator": "Abstract 全文", "predicate_reason": "原文是软件在明确硬件平台上实际运行实测，故用 runs_on 而非一般 uses。"}}], "trend_candidates": [], "no_relation_reason": ""}
dedup_review: {"decision": "new_event", "matched_ids": [], "rationale": "Canonical source/event unique; no semantic candidates or unresolved aliases in current registry."}
ingestion: {"agent": "star-digest", "issue": 316, "base_sha": "56ae2e65bf2b3218b1fbcf15224572ac6d95ec81"}
---

## 核心洞察（研究判断）
大模型推理的显存墙可由压缩加分层在消费级硬件上绕开，KV 状态分层成为单机长上下文的关键变量。

## 核实事实
锁定 420W 功耗、原厂频率下解码 320–333 token/s（较 llama.cpp 1.58–1.64 倍）、预填充 10,000 token/s；25 分钟浸泡完成 3,382 次零错误请求；作者称发布开源 v1.0.0 引擎与可复现基准。

## 验证判据与边界
论文自报口径，单一模型与单卡配置；基准分数与速度无独立复现；消费级单卡结果不外推数据中心集群。

## 研究机会与验证问题
后续核查开源引擎的独立复现、其他模型与长上下文精度损失。

## 核实记录
2026-12-30 打开 arXiv 原文核对日期、机制与数字；registry 无 ZeroLattice 既有节点。

## 原始来源
https://arxiv.org/abs/2612.47041
