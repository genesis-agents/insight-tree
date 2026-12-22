---
id: "e-n-dynamo"
parent: "n-kv2"
kind: "evidence"
title: "NVIDIA Dynamo 1.0：分离式推理运行时走向正式发布"
status: "已核实"
tags: ["NVIDIA Dynamo", "NVIDIA", "NIXL", "KV Cache", "Prefill", "Decode"]
related: ["e-n-dynamo-disaggregation", "n-kv3"]
source_key: "url:https://docs.nvidia.com/dynamo/v1.4.2/reference/releases/v1-0-0"
source_url: "https://docs.nvidia.com/dynamo/v1.4.2/reference/releases/v1-0-0"
source_type: "NVIDIA 官方版本说明"
event_date: "2026-03-12"
checked_date: "2026-12-22"
updated_at: "2026-12-22"
summary: "NVIDIA Dynamo 1.0 GA 版本明确面向分离推理、KV 优化、多模态及 Kubernetes 部署。"
event_key: "nvidia-dynamo-v1-ga-20260312"
additional_sources: []
dedup_review: {"decision": "update_existing", "matched_ids": ["e-n-dynamo-disaggregation"], "rationale": "原有待核实线索原位充实；核对直接来源，明确事件身份、与其他节点的差异及证据边界。"}
visual: {"layout": "flow", "title": "分离式推理运行时", "items": [{"title": "调度请求", "description": "选择执行资源"}, {"title": "Prefill", "description": "产生 KV 状态"}, {"title": "状态传输", "description": "跨 worker 移动状态"}, {"title": "Decode", "description": "复用状态继续生成"}], "caption": "依据官方版本说明和关联架构证据整理。"}
---

# NVIDIA Dynamo 1.0：分离式推理运行时走向正式发布

## 核心洞察（研究判断）

分离式推理从单项算法走向可部署的运行时，网络连接的对象开始包括 KV 状态、计算阶段与请求；网络价值将与端到端推理调度联动。

## 核实事实

官方 1.0 版本说明记录正式发布，涵盖分离式推理、KV Cache 优化、多模态及部署能力。

## 技术机制

Prefill 和 Decode 可分开调度；KV 状态与运行时组件需要协同，具体传输机制参见已核实 NIXL 关联证据。

## 研究机会与验证问题

- 比较聚合与分离架构的 TTFT、TPOT、吞吐及 GPU 利用率。
- 评估 KV 传输代价和网络拥塞对分离收益的影响。

## 验证判据与边界

版本说明证明软件能力及发布事件，不证明跨 Region 或跨运营主体分布式 KV 交换。

## 原始来源

https://docs.nvidia.com/dynamo/v1.4.2/reference/releases/v1-0-0

