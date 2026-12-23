---
title: "AMD Hyperloom Multi-Branch 并行搜索推理优化：MI355X 上 Qwen3-14B 吞吐提升 65%"
checked_date: "2026-12-22"
source_type: "厂商官方技术博客"
parent: "ai-compute-memory"
event_date: "2026-12-21"
event_key: "amd-hyperloom-multi-branch-20261221"
summary: "AMD 官方博客称 Hyperloom Multi-Branch 让多个智能体分支并行探索推理优化、只合并组合复测仍有效的改动；12 小时预算内在 8 卡 MI355X 上把 Qwen3-14B-FP8 每 GPU 输出吞吐相对默认 SGLang 启动提升 65%，通过精度检查，搜索成本 45.5 GPU 小时、LLM 费用低于 100 美元。"
source_url: "https://rocm.blogs.amd.com/software-tools-optimization/hyperloom-multibranch/README.html"
source_key: "url:https://rocm.blogs.amd.com/software-tools-optimization/hyperloom-multibranch/README.html"
id: "e-b91cdd64878bf7f0f5f8a5fe"
kind: "evidence"
status: "已核实"
tags: ["推理优化", "AMD", "MI355X"]
related: ["ai-infrastructure"]
entities: []
updated_at: "2026-12-22"
additional_sources: []
metrics: [{"label": "每GPU输出吞吐", "value": "提升65%", "context": "AMD官方测试：8卡MI355X、Qwen3-14B-FP8、12小时预算、相对默认SGLang启动"}]
dedup_review: {"decision": "new_event", "matched_ids": [], "rationale": "Canonical source/event unique; no semantic candidates or unresolved aliases in current registry."}
ingestion: {"agent": "star-digest", "issue": 24, "base_sha": "283e050ec79a94ff6a5c008ac52a6d41d78a346b"}
---

## 核实事实
AMD ROCm 官方博客（2026-12-21）称：Multi-Branch 多分支并行搜索、集成分支逐项复测合并、终选冷启动复测；案例为 8 卡 MI355X、Qwen3-14B-FP8、TP1、并发 64，12 小时预算实际 685 分钟，每 GPU 输出吞吐相对默认 SGLang 启动提升约 65%（终选复测 64.5%），通过 GSM8K 精度检查，成本 45.5 GPU 小时与低于 100 美元 LLM 费用；测试于 2026-10-23 在 AMD 特定配置完成。

## 验证判据与边界
数字为 AMD 官方测试自述，特定模型/硬件/并发/合成提示口径，未经独立复现；收益不保证迁移到其他工作负载。

## 核实记录
2026-12-22 核对 AMD ROCm 官方博客原文及测试配置脚注，数字按原文口径标注。

## 原始来源
https://rocm.blogs.amd.com/software-tools-optimization/hyperloom-multibranch/README.html
