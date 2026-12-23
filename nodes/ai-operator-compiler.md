---
id: "ai-operator-compiler"
parent: "ai-compute-memory"
kind: "branch"
title: "AI 推理算子与编译优化"
status: "结构"
tags: ["GPU", "TPU", "Kernel", "Compiler", "GEMM", "MoE", "算子优化"]
related: ["e-003cde232f3e597d3fdf6a3f", "e-71a08b8dccf8bfe2a3da4ac9", "e-2c4e012764d1e285c9a96ef9", "e-82cf11057499e945d3a85823", "n-kvdn", "n-fabric"]
source_key: ""
source_url: ""
source_type: ""
event_date: ""
checked_date: "2026-12-23"
updated_at: "2026-12-23"
summary: "研究 GPU/TPU 推理的核心算子、数据布局、低层编译与调度、稀疏/量化计算路径，以及性能与正确性约束下的自动优化；聚焦加速器内部算存数据流和软件硬件协同。"
entities: []
---

# AI 推理算子与编译优化

## 节点定义 / 研究内容

研究 GPU/TPU 推理的核心算子、数据布局、低层编译与调度、稀疏/量化计算路径，以及性能与正确性约束下的自动优化；聚焦加速器内部算存数据流和软件硬件协同。

## 结构演进判断（分类依据，非已证实趋势）

同一领域下已有 HBM 与先进封装关注物理存储和封装；算子编译优化控制线程、访存、数据布局、调度与低精度计算，在不改变硬件封装的情况下提高算存效率，研究对象和验证方式明确不同。AMD 的 TLX 与 vLLM 的模型特性稀疏内核为不同机构、不同技术事件。

## 研究范围与边界

不重复分类加速器间协议、跨位置 KV 迁移、物理封装或仅发布模型能力。厂商及项目自测不等于独立复验；具体收益受硬件、模型、精度、批大小及基线限制。保留相关已核实证据原位置，仅通过 related 连接。

## 可验证研究问题

- 在同一模型、批大小和任务质量门限下，编译显式调度、稀疏算子与自动搜索分别改善多少算存数据移动和延迟？
- 跨 GPU 架构及不同请求分布时，稀疏/密集和低精度 kernel 的性能交叉点如何测量并选择？

## 结构原始证据（来源直接支持的事实）

- [AMD · 2026-12-22](https://www.amd.com/en/developer/resources/technical-articles/2026/tlx-on-amd-instinct-gpus.html)：AMD 技术文章披露 TLX 对 MI350 的算子覆盖已扩展，开发者可显式控制共享内存加载、执行单元与数据布局，编译器负责布局/同步等正确性控制；属于供应商技术和生产使用声明。
- [vLLM / Red Hat · 2026-12-22](https://vllm.ai/blog/2026-12-22-ergo-activation-sparsity)：项目技术文章展示在 Ergo MoE 下投影中利用精确零激活跳过相应权重加载，开发针对不同 GPU 架构的 gather GEMM kernel；作者指出请求密度升高时密集路径反而更快。属于项目原型实验。

## 父节点

- [AI 加速器与存储架构](ai-compute-memory.md)

## 关联节点

- [AMD TLX 扩展至 MI350 的 21 类算子并进入 Meta 生产模型](e-003cde232f3e597d3fdf6a3f.md)
- [vLLM 为 Amazon Ergo 引入激活稀疏内核：B200 智能体解码提速 7%–10%、最高 16%](e-71a08b8dccf8bfe2a3da4ac9.md)
- [AMD 开源 KernelForge：智能体 48 小时无人值守优化 GPU 内核，21 个算子平均加速 1.50 倍](e-2c4e012764d1e285c9a96ef9.md)
- [SGLang 1.0.1 发布：在线 NVFP4 量化让稠密模型单卡解码提速 1.8 倍](e-82cf11057499e945d3a85823.md)
- [KVDN 与推理状态网络](n-kvdn.md)
- [AI 集群网络与互联](n-fabric.md)
