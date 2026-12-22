---
id: "e-n-patent"
parent: "n-kv4"
kind: "evidence"
title: "NVIDIA US20260228135A1：KV 逐出与跨数据中心数据平面披露"
status: "已核实"
tags: ["NVIDIA", "KV Cache", "KVDN", "专利", "跨数据中心传输"]
related: ["n-kv5", "n-kv3"]
source_key: "patent:US20260228135A1"
source_url: "https://patents.google.com/patent/US20260228135A1/en"
source_type: "公开专利申请文本"
event_date: "2026-08-06"
checked_date: "2026-12-22"
updated_at: "2026-12-22"
summary: "专利申请主题为避免恢复代价的神经网络缓存逐出；说明书披露可选跨数据中心数据平面实施方式。"
event_key: "nvidia-us20260228135a1-20260806"
additional_sources: []
dedup_review: {"decision": "update_existing", "matched_ids": [], "rationale": "原有待核实线索原位充实；核对直接来源，明确事件身份、与其他节点的差异及证据边界。"}
---

# NVIDIA US20260228135A1：KV 逐出与跨数据中心数据平面披露

## 核心洞察（研究判断）

对 KVDN 有价值的不是把专利直接等同于跨域产品，而是把缓存逐出、恢复代价与异地状态传输作为统一的成本决策问题。

## 核实事实

公开文献 US20260228135A1 的题名为 Neural network cache eviction to avoid restore。申请文本讨论缓存逐出，并在说明书披露跨数据中心传输数据平面的实施方式。

## 技术机制

推理缓存管理可考虑状态恢复成本；当数据平面允许远端移动状态时，路由、存储与重算的成本需联合评估。

## 研究机会与验证问题

- 建模不同距离、保留时间、数据规模下的重算与移动成本边界。
- 验证异地状态复用对 P99 延迟和带宽负载的净收益。

## 验证判据与边界

专利申请说明书不等于授权权利范围、部署或性能验证。此前将其直接称为跨 DC KV 交换专利不够准确。

## 原始来源

https://patents.google.com/patent/US20260228135A1/en

