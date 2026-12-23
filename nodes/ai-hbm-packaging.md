---
id: "ai-hbm-packaging"
parent: "ai-compute-memory"
kind: "branch"
title: "HBM 与先进封装"
status: "结构"
tags: ["HBM", "SRAM", "Advanced packaging", "TPU"]
related: ["o-sip", "o-cpo", "n-kv1", "e-n-kv-llmd-tpu-20261222"]
source_key: ""
source_url: ""
source_type: ""
event_date: ""
checked_date: "2026-12-22"
updated_at: "2026-12-22"
summary: "研究面向 AI 加速器的高带宽存储器堆叠、封装内存储带宽与容量、双芯/多芯封装、热与电气约束、先进封装生产能力及可制造性。"
entities: ["tech-tpu"]
---

# HBM 与先进封装

## 节点定义 / 研究内容

研究面向 AI 加速器的高带宽存储器堆叠、封装内存储带宽与容量、双芯/多芯封装、热与电气约束、先进封装生产能力及可制造性。

## 结构演进判断（分类依据，非已证实趋势）

o-cpo/o-sip 关注光 I/O 与硅光异质集成，而本分支是逻辑芯片与存储芯片的物理集成；n-kv2 的 KV 状态分层与迁移是运行时和网络问题，不能替代 HBM 带宽、封装良率和制造工艺研究。Google 11月 TPU 8i Max 系统规格与 Micron 12月 HBM 封装计划相互独立，说明存在持续技术演进和产能研究问题。

## 研究范围与边界

不将 HBM4/HBM4E 等厂商规格当作独立实测；Micron 公告明确是未来建设计划。光电共封装及跨芯片网络协议不在此分支重复记录。

## 可验证研究问题

- 同等计算量下，增加 HBM 带宽/容量和多芯封装对长上下文推理的性能提升能否独立复现？
- 热耦合、封装面积和良率怎样影响 HBM 供应与系统配置上限？

## 结构原始证据（来源直接支持的事实）

- [Micron Technology · 2026-12-17](https://investors.micron.com/news/press-release/2026/Micron-to-Invest-25-Billion-in-Marcy-New-York-for-its-First-U-S--Advanced-Packaging-Site-for-High-Bandwidth-Memory/default.aspx)：Micron 宣布拟在纽约 Marcy 投资 250 亿美元建设先进封装基地用于未来 HBM，目标 2031 年开始生产；另计划 2028 年建立试验线。属于投资与建设计划，不是已量产证据。
- [Google Cloud · 2026-11-09](https://cloud.google.com/blog/topics/ai-infrastructure/tpu-8tx-and-tpu-8i-max)：Google 宣布 TPU 8i Max 将两颗 TPU 8i 芯片集成于单个封装，称相对 TPU 8i 算力、SRAM 容量和 HBM 带宽分别翻倍。为厂商系统设计与规格披露，不是所有应用的实测加速倍数。

## 父节点

- [AI 加速器与存储架构](ai-compute-memory.md)

## 关联节点

- [硅光与异质集成](o-sip.md)
- [CPO / 光 I/O](o-cpo.md)
- [实例内 Prefix 与 KV 复用](n-kv1.md)
- [llm-d 在 TPU 上引入三层 KV 缓存](e-n-kv-llmd-tpu-20261222.md)
