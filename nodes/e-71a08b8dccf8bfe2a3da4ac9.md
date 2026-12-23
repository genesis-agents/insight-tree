---
source_type: "开源项目官方技术博客（vLLM）"
source_url: "https://vllm.ai/blog/2026-12-22-ergo-activation-sparsity"
title: "vLLM 为 Amazon Ergo 引入激活稀疏内核：B200 智能体解码提速 7%–10%、最高 16%"
checked_date: "2026-12-22"
parent: "ai-compute-memory"
event_date: "2026-12-22"
event_key: "vllm-ergo-activation-sparsity-kernels-20261222"
summary: "vLLM 2026-12-22 公布实验性稀疏内核：利用 Ergo 的 ReLU² 激活使路由专家下投影输入 84%–97% 精确为零，跳过对应权重行加载；B200 上 AgentX 4–32 个并发编码智能体会话单用户解码提速 7%–10%，随机提示词最高 16%，稀疏路径默认关闭。"
source_key: "url:https://vllm.ai/blog/2026-12-22-ergo-activation-sparsity"
id: "e-71a08b8dccf8bfe2a3da4ac9"
kind: "evidence"
status: "已核实"
tags: ["激活稀疏", "MoE 推理", "vLLM", "Ergo"]
related: []
entities: ["tech-decode"]
updated_at: "2026-12-22"
additional_sources: []
metrics: [{"label": "AgentX 单用户解码提速", "value": "7%–10%", "context": "vLLM 自测：两台 8×B200 节点、4–32 并发编码智能体会话、实验性稀疏内核；随机提示词最高 16%，大 batch 切回稠密路径"}]
dedup_review: {"decision": "new_event", "matched_ids": ["e-82cf11057499e945d3a85823"], "rationale": "近邻分别为 AMD KernelForge 内核优化、AMD Hyperloom 推理优化与 SGLang NVFP4 量化；本条机制是利用 ReLU² 精确零激活跳过 MoE 专家权重行，主体、模型与实验条件均独立。"}
ingestion: {"agent": "star-digest", "issue": 26, "base_sha": "53cb73063628b7b246cedb774d1ec2083db0e080"}
---

## 核心洞察（研究判断）
模型激活函数选择直接决定推理内核可跳过的权重流量，架构与服务栈协同设计成为 MoE 降本维度，收益窗口由并发 batch 决定。

## 核实事实
vLLM 官方博客（2026-12-22）称：Ergo 为 1.1 万亿参数 MoE、每 token 激活约 550 亿参数，路由专家用 MXFP4 权重；batch 16 时路由专家 GEMM2 输入 84%–97% 精确为零，可跳过 76%–97% 权重行；Hopper 与 Blackwell 实验内核以 gathered GEMM 跳过全零行、无需剪枝或微调；两台 8×B200 节点（prefill/decode 分离）AgentX 基准 4–32 并发会话单用户解码提速 7%–10%，16 会话时由 295 升至 325 tokens/s/用户，随机提示词最高快 16%；B300 上整个 MoE 阶段加速 1.24–1.30 倍；默认每步超过 64 tokens 切回稠密路径，稀疏路径在提案实现中默认关闭。

## 验证判据与边界
北美开源项目与云厂商模型的技术披露；增益为 vLLM 团队自测、依赖 Ergo 的 ReLU² 结构与中等解码 batch，大 batch 下稠密路径更快；实验性功能默认关闭，非生产默认配置的独立复现。

## 研究机会与验证问题
跟踪稀疏路径合入主线与默认开启条件，及其在其他 ReLU² 模型与 ROCm 移植上的同条件复现数据。

## 核实记录
2026-12-22 打开 vLLM 官方原文核对发布日期、84%–97% 稀疏度、AgentX 条件（两台 8×B200、4–32 并发）与 64 tokens 切回稠密、默认关闭等边界；与 registry 现有推理优化证据比对无同源重复。自测与独立验证已区分。

## 原始来源
https://vllm.ai/blog/2026-12-22-ergo-activation-sparsity
