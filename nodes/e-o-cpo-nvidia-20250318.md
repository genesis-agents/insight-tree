---
id: "e-o-cpo-nvidia-20250318"
parent: "o-cpo"
kind: "evidence"
title: "NVIDIA 公布硅光 CPO 网络交换机"
status: "已核实"
tags: []
related: ["n-scaleout", "o-sip"]
source_key: "url:https://nvidianews.nvidia.com/news/nvidia-spectrum-x-co-packaged-optics-networking-switches-ai-factories"
source_url: "https://nvidianews.nvidia.com/news/nvidia-spectrum-x-co-packaged-optics-networking-switches-ai-factories"
source_type: "企业官方公告"
event_date: "2025-03-18"
checked_date: "2026-12-22"
updated_at: "2026-12-22"
summary: "NVIDIA 于 GTC 发布 Spectrum-X 与 Quantum-X 硅光网络交换机，利用共封装光学集成电子及光互连。"
event_key: "nvidia-spectrumx-quantumx-cpo-announce-20250318"
entities: ["org-nvidia", "tech-cpo", "tech-silicon-photonics"]
visual: {"layout": "flow", "title": "共封装光学交换机原理示意", "items": [{"title": "交换芯片", "description": "处理集群中的网络流量"}, {"title": "共封装光学", "description": "通过集成硅光实现电—光互联"}, {"title": "光纤链路", "description": "承载设备间的高速光连接"}], "caption": "依据官方发布内容整理的机制示意，不是厂商原图，不代表实际内部封装细节。"}
metrics: []
additional_sources: []
dedup_review: {"decision": "baseline_reviewed", "matched_ids": [], "rationale": "对既有节点检查了规范化信源及事件标识，未发现硬重复；保留原有证据与历史。"}
---

# NVIDIA 公布硅光 CPO 网络交换机

## 核心洞察（研究判断）

CPO 将光电转换向交换 ASIC 靠拢，改变高速电通道长度与系统热、供电、运维之间的权衡；关键竞争点是系统级共同设计。

## 核实事实

NVIDIA 于 GTC 发布 Spectrum-X 与 Quantum-X 硅光网络交换机，利用共封装光学集成电子及光互连。

## 验证判据与边界

该记录核实公开宣布及技术路线；发布稿中的能耗、可靠性及规模指标是厂商声明，未独立验证。

## 原始来源

- [NVIDIA 公布硅光 CPO 网络交换机](https://nvidianews.nvidia.com/news/nvidia-spectrum-x-co-packaged-optics-networking-switches-ai-factories)
- 来源日期：2025-03-18
- 核实日期：2026-12-22

## 父节点

- [CPO / 光 I/O](o-cpo.md)

## 关联节点

- [Scale-out / AI 以太网](n-scaleout.md)
- [硅光与异质集成](o-sip.md)

## 研究机会与验证问题

在同等端口速率、误码率和环境下比较可插拔与 CPO 的总能效、热管理、故障隔离以及现场维护。
