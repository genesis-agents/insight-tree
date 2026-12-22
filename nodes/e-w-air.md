---
id: "e-w-air"
parent: "w-ai-ran"
kind: "evidence"
title: "SoftBank / NVIDIA：GPU 软件 PHY 的室外 AI-RAN 试验"
status: "已核实"
tags: ["SoftBank", "NVIDIA", "AI-RAN", "RAN", "GPU", "MU-MIMO", "O-RAN"]
related: ["e-w-air-alliance"]
source_key: "url:https://softbank.jp/en/corp/news/press/sbkk/2025/20251029_02"
source_url: "https://www.softbank.jp/en/corp/news/press/sbkk/2025/20251029_02/"
source_type: "运营商官方试验公告"
event_date: "2025-10-29"
checked_date: "2026-12-22"
updated_at: "2026-12-22"
summary: "SoftBank 在 Santa Clara NVIDIA 园区公开 AITRAS 室外试验：GPU 加速的软件 PHY、O-RAN 7.2x 和 16 层下行 MU-MIMO。"
event_key: "softbank-nvidia-aitras-outdoor-20251029"
additional_sources: []
dedup_review: {"decision": "update_existing", "matched_ids": ["e-w-air-alliance"], "rationale": "原有待核实线索原位充实；核对直接来源，明确事件身份、与其他节点的差异及证据边界。"}
visual: {"layout": "flow", "title": "AI-RAN 室外验证链路", "items": [{"title": "O-RU", "description": "开放射频单元"}, {"title": "O-RAN 7.2x", "description": "前传分割"}, {"title": "GPU 软件 DU", "description": "软件 PHY / MU-MIMO"}, {"title": "用户设备", "description": "室外无线试验"}], "caption": "基于 SoftBank 公告的概念链路。"}
metrics: [{"label": "下行空间层", "value": "16", "context": "公告所述室外试验"}, {"label": "频谱效率 / 吞吐", "value": "约 3×", "context": "相对 4 层的厂商试验比较"}]
---

# SoftBank / NVIDIA：GPU 软件 PHY 的室外 AI-RAN 试验

## 核心洞察（研究判断）

研究重点是无线基带从专用硬件向可编程计算迁移时，能否在真实无线环境里保持高频谱效率和严格实时约束；AI-RAN 的竞争点不只是共享 GPU。

## 核实事实

- SoftBank 公告描述 GPU 上运行的软件 PHY，以及 O-RAN 7.2x 接口的室外试验。
- 公告称下行 MU-MIMO 由 4 层扩展至 16 层时，频谱效率和吞吐约为原来的 3 倍。

## 技术机制

通用 O-RU 与软件化 DU 解耦；GPU 承担 PHY 基带处理，多用户空间层通过波束与调度实现复用。

## 研究机会与验证问题

- 比较高负载时 PHY deadline、尾部时延、设备功耗与每比特能效。
- 评估多小区干扰和异构业务并发下，AI 工作负载是否与实时 PHY 资源竞争。

## 验证判据与边界

这是运营商公告内的室外试验及其对比口径，不代表商用网络覆盖或普遍性能。

## 原始来源

https://www.softbank.jp/en/corp/news/press/sbkk/2025/20251029_02/

