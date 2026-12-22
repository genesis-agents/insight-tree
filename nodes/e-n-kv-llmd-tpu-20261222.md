---
id: "e-n-kv-llmd-tpu-20261222"
parent: "n-kv2"
kind: "evidence"
title: "llm-d 在 TPU 上引入三层 KV 缓存"
status: "已核实"
tags: ["KV缓存", "TPU", "推理"]
related: ["n-kv1", "n-kv3"]
source_key: "url:https://llm-d.ai/blog/scaling-256k-tpu-tiered-kv-cache-on-llm-d"
source_url: "https://llm-d.ai/blog/scaling-256k-tpu-tiered-kv-cache-on-llm-d"
source_type: "项目官方技术博客"
event_date: "2026-12-22"
checked_date: "2026-12-22"
updated_at: "2026-12-22"
summary: "llm-d 官方博客称其 1.0 版将 TPU HBM、主机内存与共享 POSIX 存储组成三层 KV 缓存并配前缀感知路由，在 Google Cloud TPU v7 上处理 256k token 编程轨迹时中位 TTFT 最多降低 91.4%、输入吞吐提升 66%。"
event_key: "llm-d-tpu-three-tier-kv-cache-20261222"
entities: ["project-llm-d", "org-google", "tech-tpu", "tech-kv-cache", "tech-prefix"]
visual: {"layout": "layers", "title": "TPU 推理的三级 KV 缓存", "items": [{"title": "L1 · TPU HBM", "description": "加速器本地高带宽内存"}, {"title": "L2 · 主机内存", "description": "保留跨请求可复用状态"}, {"title": "L3 · 共享 POSIX 存储", "description": "进一步扩大 KV 状态共享与留存范围"}], "caption": "依据 llm-d 官方博客归纳存储层次；前缀感知路由与缓存查找联动。示意不表达未披露的内部具体策略。"}
metrics: [{"label": "中位 TTFT", "value": "最多降低 91.4%", "context": "厂商/项目官方测试；Google Cloud TPU v7、256k token 编程轨迹"}, {"label": "输入吞吐", "value": "提升 66%", "context": "相同官方测试口径，非所有负载的通用结论"}]
additional_sources: []
dedup_review: {"decision": "baseline_reviewed", "matched_ids": [], "rationale": "对既有节点检查了规范化信源及事件标识，未发现硬重复；保留原有证据与历史。"}
---

# llm-d 在 TPU 上引入三层 KV 缓存

## 核心洞察（研究判断）

KV Cache 正由加速器内部的临时状态演变为分层存储与路由的共同对象，存储位置、命中率与网络代价需要联合决策。

## 核实事实

llm-d 官方博客（2026-12-22 发布）称：llm-d 1.0 将 TPU HBM、主机内存与共享 POSIX 存储组成三层 KV 缓存，并配前缀感知路由；在 Google Cloud TPU v7 上处理 256k token 编程轨迹时，中位 TTFT 最多降低 91.4%（11.6 倍）、输入吞吐提升 66%。

## 验证判据与边界

指标为项目方在特定工作负载（256k token 编程轨迹）与 TPU v7 环境下的自测口径，未经独立复现；跨集群、跨地域 KV 分发的成立条件不在本证据范围内。

## 原始来源

- [llm-d 在 TPU 上引入三层 KV 缓存](https://llm-d.ai/blog/scaling-256k-tpu-tiered-kv-cache-on-llm-d)
- 来源日期：2026-12-22
- 核实日期：2026-12-22

## 父节点

- [集群内共享与迁移](n-kv2.md)

## 关联节点

- [实例内 Prefix 与 KV 复用](n-kv1.md)
- [KV 感知路由](n-kv3.md)

## 研究机会与验证问题

复现 256k token 编程轨迹与基线，进一步验证跨节点共享存储压力及缓存冷启动；单独测量不同工作负载的收益。
