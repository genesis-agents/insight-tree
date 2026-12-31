---
source_type: "开源仓库初始发布提交（GitHub）"
source_url: "https://github.com/MoonshotAI/MoonEP-PPU/commit/dc234e8f"
summary: "MoonEP for PPU 初始发布：复制高负载专家跨 PPU 平衡专家并行计算，默认每 rank 填充前恰处理 S×K 行，附 M890P 基准与完整 dispatch/combine 实现。"
event_date: "2026-12-30"
event_key: "moonshot-moonep-ppu-initial-release-20261230"
checked_date: "2026-12-30"
title: "Moonshot AI 开源 MoonEP-PPU：将 MoE 专家并行扩展到国产 PPU，每 rank 恰处理 S×K 行"
parent: "n-fabric"
source_key: "url:https://github.com/MoonshotAI/MoonEP-PPU/commit/dc234e8f"
id: "e-7f2eaa2d09fdca1ee19d15fe"
kind: "evidence"
status: "已核实"
tags: ["MoonEP", "MoE", "专家并行", "PPU"]
related: []
entities: []
updated_at: "2026-12-30"
additional_sources: []
metrics: [{"label": "每 rank 处理行数", "value": "S×K 行", "context": "填充前默认口径，S 为每 rank token 数、K 为每 token 专家数，README 自述"}]
ontology_review: {"entities": [{"key": "moonep", "mention": "MoonEP", "verification": "仓库 README 称 MoonEP 通过复制忙专家跨 PPU 平衡 MoE 专家并行计算。", "candidate": {"name": "MoonEP", "type": "project", "aliases": ["MoonEP", "MoonEP-PPU", "MoonEP for PPU"], "distinct_from": {}}}, {"key": "ep", "mention": "专家并行", "verification": "README 称其平衡 mixture-of-experts 的 expert-parallel computation。", "candidate": {"name": "Expert Parallelism", "type": "concept", "aliases": ["Expert Parallelism", "专家并行"], "distinct_from": {}}}], "relations": [{"subject": "moonep", "predicate": "implements", "object": "ep", "statement": "MoonEP 在 PPU 上实现复制高负载专家的专家并行负载均衡。", "boundary": "限初始发布实现与 M890P 基准。", "verification": "README 明确机制与每 rank S×K 行口径。", "semantics": {"subject_role": "software", "object_role": "technical_mechanism", "mode": "development", "source_locator": "README 首段", "predicate_reason": "MoonEP 是实现专家并行机制的软件库，故用 implements。"}}], "trend_candidates": [], "no_relation_reason": ""}
dedup_review: {"decision": "new_event", "matched_ids": [], "rationale": "Canonical source/event unique; no semantic candidates or unresolved aliases in current registry."}
ingestion: {"agent": "star-digest", "issue": 326, "base_sha": "dace0787f806c9a5f75f89c035ab24d5ffc14e7a"}
---

## 核心洞察（研究判断）
MoE 专家并行的负载均衡与通信库从 CUDA 生态补齐到非 CUDA 加速器，复制专家路线成为跨平台可移植的平衡手段。

## 核实事实
README 称 S 为每 rank 输入 token 数、K 为每 token 选专家数；通信默认最多用八个 SM；基准表给出 EP 8–64 的 planning/prefetch/dispatch/combine 微秒级时延（M890P）。

## 验证判据与边界
初始开源发布与作者基准，非独立复现；需 PPU SDK 与 PPU 版 PyTorch，与 CUDA 版 MoonEP 同 import 名须隔离环境。

## 研究机会与验证问题
后续核查真实 MoE 模型训练中的端到端收益与 M890P 之外 PPU 型号的可用性。

## 核实记录
2026-12-30 打开 GitHub 提交原文核对 README 机制、基准与 2026/12 更新条目；registry 无 MoonEP 既有节点。

## 原始来源
https://github.com/MoonshotAI/MoonEP-PPU/commit/dc234e8f
