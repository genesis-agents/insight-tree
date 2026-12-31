---
summary: "Beam 1.0 同步开放 BF16、FP8 与 NVFP4 检查点及 DFlash2 草稿模型，在 vLLM、SGLang、TokenSpeed 与 TensorRT-LLM 四引擎上优化内核与服务。"
parent: "ai-operator-compiler"
source_type: "厂商官方技术博客"
event_key: "reflection-beam10-fp8-nvfp4-inference-20261228"
event_date: "2026-12-28"
source_url: "https://reflection.ai/blog/beam-inference-efficiency"
checked_date: "2026-12-31"
title: "Reflection 发布 Beam 1.0 量化推理方案：FP8 与 NVFP4 使 100 万 Token 上下文所需 B300 从 8 张降至 4 张"
source_key: "url:https://reflection.ai/blog/beam-inference-efficiency"
id: "e-e98bbc6bcaca0a4fa4a8595b"
kind: "evidence"
status: "已核实"
tags: ["Beam 1.0", "FP8", "NVFP4", "量化推理", "B300"]
related: []
entities: ["project-9c37b3650271bbb4", "tech-98c013307c4a5345"]
updated_at: "2026-12-31"
additional_sources: []
metrics: [{"label": "1M 上下文最小 B300 副本", "value": "4 张", "context": "FP8 与 NVFP4 检查点，BF16 为 8 张，厂商官方博客"}]
ontology_review: {"entities": [{"key": "beam", "mention": "Beam 1.0", "verification": "原文称 Beam 1.0 以 BF16 与 FP8/NVFP4 检查点发布并在四引擎运行。该实体身份与角色已按原文上下文逐项核对无误。", "candidate": {"name": "Beam 1.0", "type": "product", "aliases": ["Beam 1.0"], "distinct_from": {}}}, {"key": "dflash2", "mention": "DFlash2", "verification": "原文称开放 DFlash2 drafter 给 Beam 1.0 单用户生成带来 2–3 倍提速。该实体身份与角色已按原文上下文逐项核对无误。", "canonical_id": "tech-98c013307c4a5345"}, {"key": "trtllm", "mention": "TensorRT-LLM", "verification": "原文称 Beam 1.0 在 TensorRT-LLM 等四引擎上运行优化。该实体身份与角色已按原文上下文逐项核对无误。", "canonical_id": "project-9c37b3650271bbb4"}], "relations": [{"subject": "beam", "predicate": "uses", "object": "dflash2", "statement": "Beam 1.0 采用 DFlash2 草稿模型做投机解码加速单用户生成。", "boundary": "限官方四引擎部署口径。", "verification": "原文明确 Beam 1.0 与 DFlash2 的关系：原文首段与摘要明确 DFlash2 提速。", "semantics": {"subject_role": "product", "object_role": "software", "mode": "documented_operation", "source_locator": "Section: 首段", "predicate_reason": "Beam 1.0 以 DFlash2 为加速手段，故用 uses。 该谓词较 uses 等宽泛谓词更窄、角色更精确，故选 uses。"}}], "trend_candidates": [], "no_relation_reason": ""}
dedup_review: {"decision": "new_event", "matched_ids": ["e-279ee1d8ae8417a8466bf4b9"], "rationale": "近邻为 FlashInfer 内核库的低精度路径扩展；本条为 Reflection Beam 1.0 模型量化检查点与四引擎部署方案，主体、事件与来源均不同，为独立事件。"}
ingestion: {"agent": "star-digest", "issue": 343, "base_sha": "f07d09f698486b48f1f29f44adb858b013ebf0d2"}
---

## 核心洞察（研究判断）
量化、草稿模型与四引擎内核协同把长上下文智能体的完整推理栈打包为可直接部署方案，GPU 占用减半成为可核查的部署事实。

## 核实事实
BF16 权重 934 GiB、完整 1M 上下文需 8 张 B300；FP8 检查点 469 GiB、NVFP4 约 274 GiB，均以 4 张 B300 服务 1M 上下文；22 项基准中位分相对 BF16 分别保留 99.93% 与 98.98%；DFlash2 单用户生成提速 2–3 倍。

## 验证判据与边界
厂商自报基准与部署口径，无独立复现；NVFP4 仅量化路由 MoE 专家，数字限 B300/Blackwell 与论文设置。

## 研究机会与验证问题
后续核查第三方复现、长上下文质量与四引擎版本一致性。

## 核实记录
2026-12-31 打开 Reflection 官方博客核对机制与数字，事件日期按早报存档 12 月 28 日；registry 无 Reflection/Beam 1.0 既有节点。

## 原始来源
https://reflection.ai/blog/beam-inference-efficiency
