---
id: "ai-compute-memory"
parent: "ai-infrastructure"
kind: "domain"
title: "AI 加速器与存储架构"
status: "结构"
tags: ["GPU", "TPU", "Google Cloud", "SRAM", "HBM"]
related: ["n-scaleup", "n-kv1", "n-kv2", "e-n-kv-llmd-tpu-20261222"]
source_key: ""
source_url: ""
source_type: ""
event_date: ""
checked_date: "2026-12-22"
updated_at: "2026-12-22"
summary: "研究 AI 计算芯片（GPU/TPU 等）、计算数据流、片上 SRAM、封装内 HBM、主机内存与计算资源配比；重点是算存体系的物理容量、带宽、延迟及单位工作负载能耗。"
entities: ["org-google", "tech-tpu"]
---

# AI 加速器与存储架构

## 节点定义 / 研究内容

研究 AI 计算芯片（GPU/TPU 等）、计算数据流、片上 SRAM、封装内 HBM、主机内存与计算资源配比；重点是算存体系的物理容量、带宽、延迟及单位工作负载能耗。

## 结构演进判断（分类依据，非已证实趋势）

对比 n-scaleup 的加速器之间互联，以及 n-kv1/n-kv2/n-kvdn 的前缀缓存和跨位置状态复用，本领域解决加速器内部算存容量带宽和封装约束；与光通信 o-sip/o-cpo 的光电集成目的不同。本周 Micron HBM 封装计划及 Google TPU 双芯系统提供两条独立的技术与供应侧依据。

## 研究范围与边界

通信互联协议、KV 语义复用和跨位置迁移仍属于既有网络主题；关联既有 TPU 分层缓存证据仅用于说明研究接口，不证明本领域全部机制。

## 可验证研究问题

- 在固定上下文长度、批大小和精度下，计算利用率对 HBM 带宽、容量、SRAM 和主机内存的敏感度如何？
- 不同封装和内存配置的热约束、良率及成本如何影响有效 token 吞吐？

## 结构原始证据（来源直接支持的事实）

- [Micron Technology · 2026-12-17](https://investors.micron.com/news/press-release/2026/Micron-to-Invest-25-Billion-in-Marcy-New-York-for-its-First-U-S--Advanced-Packaging-Site-for-High-Bandwidth-Memory/default.aspx)：Micron 宣布拟在纽约 Marcy 投资 250 亿美元建设先进封装基地用于未来 HBM，目标 2031 年开始生产；另计划 2028 年建立试验线。属于投资与建设计划，不是已量产证据。
- [Google Cloud · 2026-11-09](https://cloud.google.com/blog/topics/ai-infrastructure/tpu-8tx-and-tpu-8i-max)：Google 宣布 TPU 8i Max 将两颗 TPU 8i 芯片集成于单个封装，称相对 TPU 8i 算力、SRAM 容量和 HBM 带宽分别翻倍。为厂商系统设计与规格披露，不是所有应用的实测加速倍数。

## 父节点

- [AI 算力基础设施](ai-infrastructure.md)

## 关联节点

- [Scale-up / 超节点互联](n-scaleup.md)
- [实例内 Prefix 与 KV 复用](n-kv1.md)
- [集群内共享与迁移](n-kv2.md)
- [llm-d 在 TPU 上引入三层 KV 缓存](e-n-kv-llmd-tpu-20261222.md)
