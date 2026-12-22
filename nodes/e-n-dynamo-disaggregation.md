---
id: "e-n-dynamo-disaggregation"
parent: "n-kv2"
kind: "evidence"
title: "NVIDIA Dynamo：分离推理与 NIXL KV 传输"
status: "已核实"
tags: []
related: ["n-kv3", "n-kv4"]
source_key: "url:https://docs.nvidia.com/dynamo/dev/knowledge-base/concepts/system-architecture/disaggregated-serving"
source_url: "https://docs.nvidia.com/dynamo/dev/knowledge-base/concepts/system-architecture/disaggregated-serving"
source_type: "企业官方技术文档"
event_date: ""
checked_date: "2026-12-22"
updated_at: "2026-12-22"
summary: "官方 Dynamo 文档描述了 prefill/decode 分离：路由组件选择处理 worker，KV 状态由传输组件在 worker 间搬运，并支持非阻塞传输。"
event_key: "nvidia-dynamo-disaggregated-serving-nixl-documentation"
entities: ["org-nvidia", "project-nvidia-dynamo", "tech-nixl", "tech-kv-cache", "tech-prefill", "tech-decode"]
visual: {"layout": "flow", "title": "Dynamo 分离式推理：KV 状态传输", "items": [{"title": "Prefill worker", "description": "根据输入 token 计算 KV 状态"}, {"title": "NIXL KV transfer", "description": "在 prefill 与 decode worker 间传输 KV 状态"}, {"title": "Decode worker", "description": "利用传入的 KV 状态继续生成"}], "caption": "依据 NVIDIA Dynamo 技术文档整理；路由器负责选择相应 worker。仅说明 worker 间传输，不推出跨 Region 或跨运营主体能力。"}
metrics: []
additional_sources: []
dedup_review: {"decision": "baseline_reviewed", "matched_ids": [], "rationale": "对既有节点检查了规范化信源及事件标识，未发现硬重复；保留原有证据与历史。"}
---

# NVIDIA Dynamo：分离推理与 NIXL KV 传输

## 核心洞察（研究判断）

推理状态第一次成为调度与传输共同处理的对象：Prefill/Decode 分离只有在 KV 传输与计算代价共同优化时才带来收益。

## 核实事实

官方 Dynamo 文档描述了 prefill/decode 分离：路由组件选择处理 worker，KV 状态由传输组件在 worker 间搬运，并支持非阻塞传输。

## 验证判据与边界

文档支持 worker 间 KV 移动；没有据此确认跨区域、跨运营主体或远距离部署。文档未标明本次页面发布日期。

## 原始来源

- [NVIDIA Dynamo：分离推理与 NIXL KV 传输](https://docs.nvidia.com/dynamo/dev/knowledge-base/concepts/system-architecture/disaggregated-serving)
- 来源日期：未提供
- 核实日期：2026-12-22

## 父节点

- [集群内共享与迁移](n-kv2.md)

## 关联节点

- [KV 感知路由](n-kv3.md)
- [跨集群 KV 传输](n-kv4.md)

## 研究机会与验证问题

构建 worker 间 KV 迁移开销模型，测量不同上下文长度、并发与链路拥塞下的 TTFT/TPOT；不把集群内能力外推到跨 Region。
