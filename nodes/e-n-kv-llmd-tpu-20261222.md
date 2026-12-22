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
---

# llm-d 在 TPU 上引入三层 KV 缓存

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
