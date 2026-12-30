---
event_key: "pytorch-index-select-backward-amd-20261229"
checked_date: "2026-12-29"
parent: "ai-operator-compiler"
event_date: "2026-12-29"
summary: "Meta 与 AMD 贡献者重构 PyTorch 在 AMD Instinct MI300X/MI350X 上的 index_select 反向路径，用排序分块归约替代重复索引的原子 scatter-add，新路径挂在 index_add_ 之下，不改模型与 API。"
source_url: "https://pytorch.org/blog/from-atomic-contention-to-100x-speedups-redesigning-pytorchs-index_select-backward-on-amd-gpus/"
source_type: "厂商官方技术博客（PyTorch）"
title: "PyTorch 重构 AMD GPU 上 index_select 反向路径：排序分块归约替代原子 scatter-add"
source_key: "url:https://pytorch.org/blog/from-atomic-contention-to-100x-speedups-redesigning-pytorchs-index_select-backward-on-amd-gpus"
id: "e-a90d9817edae6eaaad1e1eb3"
kind: "evidence"
status: "已核实"
tags: ["PyTorch", "index_select", "AMD", "MI300X", "MI350X", "Meta"]
related: []
entities: ["org-240389f4b730bad4"]
updated_at: "2026-12-29"
additional_sources: []
metrics: []
ontology_review: {"entities": [{"key": "pytorch", "mention": "PyTorch", "verification": "原文为 PyTorch 官网博客，主题是 PyTorch index_select 反向路径重构。", "candidate": {"name": "PyTorch", "type": "project", "aliases": ["PyTorch"], "distinct_from": {}}}, {"key": "amd", "mention": "AMD", "verification": "原文称 Meta 与 AMD 贡献者共同重构，目标硬件为 AMD Instinct GPU。", "canonical_id": "org-240389f4b730bad4"}, {"key": "meta", "mention": "Meta", "verification": "原文称 Meta 与 AMD 贡献者重构该路径，Meta 部分生产模型验证步时下降。该身份与角色均由本条一手来源原文直接支持，非仅凭名称推断。", "candidate": {"name": "Meta", "type": "organization", "aliases": ["Meta", "Meta Platforms"], "distinct_from": {"org-665c5d137a19ab1c": "MetaOptics 为新加坡光学公司，与 Meta Platforms 无关。"}}}, {"key": "mi300x", "mention": "MI300X", "verification": "原文基准硬件之一，峰值加速 119 倍。该身份与角色均由本条一手来源原文直接支持，非仅凭名称推断。", "candidate": {"name": "AMD Instinct MI300X", "type": "product", "aliases": ["AMD Instinct MI300X", "MI300X"], "distinct_from": {}}}, {"key": "mi350x", "mention": "MI350X", "verification": "原文基准硬件之一，峰值加速 100 倍。该身份与角色均由本条一手来源原文直接支持，非仅凭名称推断。", "candidate": {"name": "AMD Instinct MI350X", "type": "product", "aliases": ["AMD Instinct MI350X", "MI350X"], "distinct_from": {"product-b44b0fdeea656059": "MI350 为既有实体，MI350X 是其 X 后缀型号，原文明确区分。"}}}], "relations": [{"subject": "pytorch", "predicate": "runs_on", "object": "mi300x", "statement": "PyTorch index_select 反向新路径在 AMD Instinct MI300X 上运行并实测。", "boundary": "限原文基准配置（ROCm 7.0.2、D=128/256、M≥1,000,000）。", "verification": "原文 TL;DR 与基准节明确新路径面向 MI300X/MI350X 并给出实测加速。", "semantics": {"subject_role": "software", "object_role": "compute_platform", "mode": "production", "source_locator": "Section: TL;DR 与 Performance benchmarks 节", "predicate_reason": "原文是软件在明确硬件平台上运行实测，故用 runs_on 而非一般 uses。"}}, {"subject": "meta", "predicate": "participates_in_development", "object": "pytorch", "statement": "Meta 贡献者参与重构 PyTorch index_select 反向路径。", "boundary": "限原文所述该内核路径，非 PyTorch 整体开发归属。", "verification": "原文首句称 Meta and AMD contributors redesigned 该路径。", "semantics": {"subject_role": "research_contributor", "object_role": "software", "mode": "development", "source_locator": "Section: TL;DR 首句", "predicate_reason": "原文证明组织团队参与开发而非独占研发，故用 participates_in_development。"}}], "trend_candidates": [], "no_relation_reason": ""}
dedup_review: {"decision": "new_event", "matched_ids": [], "rationale": "Canonical source/event unique; no semantic candidates or unresolved aliases in current registry."}
ingestion: {"agent": "star-digest", "issue": 299, "base_sha": "a735dbcd4f789e7990a6a846337232f78a7a63b3"}
---

## 核心洞察（研究判断）
推荐模型重复 ID 批次的梯度竞争在内核层消除，AMD GPU 训练栈的算子短板逐个补齐。

## 核实事实
MI300X 峰值加速 119 倍、MI350X 100 倍，几何平均加速分别为 6.7 倍与 5.6 倍；Meta 部分生产模型端到端训练步时下降 5%–8%。适用条件：MI300X/MI350X、bf16/fp16/fp32、D=128/256、M≥1,000,000，确定性模式仍走 index_put_，不支持形状回退原内核。

## 验证判据与边界
厂商博客自测口径（ROCm 7.0.2、1000W 功耗上限），无独立复现；加速倍数针对重复索引倾斜分布，均匀分布收益小。

## 研究机会与验证问题
后续核查该路径进入 PyTorch 正式版本的时间与 FBGEMM group_index_select 的同等收益。

## 核实记录
2026-12-29 打开 PyTorch 官网博客原文核对机制、数字与适用条件；registry 无 index_select 既有节点。

## 原始来源
https://pytorch.org/blog/from-atomic-contention-to-100x-speedups-redesigning-pytorchs-index_select-backward-on-amd-gpus/
