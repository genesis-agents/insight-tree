---
id: "e-o-micro"
parent: "o-microled"
kind: "evidence"
title: "Hyperlume / Credo：宽并行 microLED 光互联"
status: "已核实"
tags: ["Hyperlume", "Credo", "microLED", "光互联", "NRZ", "ALC"]
related: ["o-microled"]
source_key: "url:https://investors.credosemi.com/news-events/news/news-details/2025/Credo-to-Acquire-Hyperlume-Inc-/default.aspx"
source_url: "https://investors.credosemi.com/news-events/news/news-details/2025/Credo-to-Acquire-Hyperlume-Inc-/default.aspx"
source_type: "企业官方公告及技术博客"
event_date: "2025-09-29"
checked_date: "2026-12-22"
updated_at: "2026-12-22"
summary: "Credo 官方宣布收购 Ottawa 的 Hyperlume；后续技术博客提出 microLED 阵列宽并行短距光互联。"
event_summary: "Credo 官方宣布收购 Ottawa 的 Hyperlume，该公司专注芯片间 microLED 光互联。"
event_key: "credo-hyperlume-acquisition-20250929"
additional_sources: [{"source_url": "https://credosemi.com/blogs/microled-technology-bringing-reliability-longer-reach-and-lower-power-to-high-throughput-ai-fabrics/", "source_key": "url:https://credosemi.com/blogs/microled-technology-bringing-reliability-longer-reach-and-lower-power-to-high-throughput-ai-fabrics", "title": "Credo 技术博客 · 2026-04-22", "claim": "阵列、光纤束、低速多通道、冗余。", "published_date": "2026-04-22"}, {"source_url": "https://credosemi.com/blogs/microled-technology-enabling-new-reliable-interconnect-form-factors-for-high-throughput-ai-fabrics/", "source_key": "url:https://credosemi.com/blogs/microled-technology-enabling-new-reliable-interconnect-form-factors-for-high-throughput-ai-fabrics", "title": "Credo 技术博客 · 2026-04-30", "claim": "ALC、NPO/CPO 方向及距离目标。", "published_date": "2026-04-30"}]
dedup_review: {"decision": "update_existing", "matched_ids": [], "rationale": "原有待核实线索原位充实；核对直接来源，明确事件身份、与其他节点的差异及证据边界。"}
visual: {"layout": "flow", "title": "宽并行光互联：从高速串行转向阵列", "items": [{"title": "microLED 发光阵列", "description": "多个低速光通道并行发射"}, {"title": "光纤束", "description": "独立并行光路径"}, {"title": "探测器阵列", "description": "恢复多路数据"}, {"title": "通道管理", "description": "检测失效并切换冗余通道"}], "caption": "根据 Credo 技术博客绘制概念机制；非产品内部原理图。"}
metrics: [{"label": "总带宽示例", "value": "200G", "context": "博客示例，非实测产品规格"}, {"label": "单通道速率", "value": "<10 Gb/s", "context": "示例中的低速通道"}, {"label": "ALC 距离方向", "value": "10–30 m", "context": "2026-04-30 技术博客方向"}]
---

# Hyperlume / Credo：宽并行 microLED 光互联

## 核心洞察（研究判断）

短距光互联的关键变化不只是更换光源，而是把高速串行链路的调制、能耗和容错约束重构为低速并行光通道及阵列控制问题。值得研究的是从发光器件到通道管理的系统级协同。

## 核实事实

- 2025-09-29：Credo 宣布已收购 Hyperlume，该公司专注芯片间 microLED 光互联。
- 2026-04-22：Credo 技术博客描述密集发光阵列、探测器阵列与光纤束构成的并行通道，以及备份通道机制。
- 2026-04-30：Credo 将 10–30 米 ALC（Active LED Cable）与近封装、共封装光学列为技术演进方向。

## 技术机制

以大量较低速率光通道替代少数高速串行通道；系统可利用简单 NRZ 调制和多通道冗余。通道并行增加了阵列一致性、耦合、通道偏斜与可靠性控制的新要求。

## 研究机会与验证问题

- 验证在相同总带宽、误码率和链路长度约束下，microLED 并行链路能否实现更优系统 pJ/bit。
- 研究阵列耦合、温漂、通道失效检测与备份切换的联合设计。
- 对比电缆、VCSEL/硅光与 microLED 的适用距离、密度及可制造性。

## 验证判据与边界

收购为已核实事件；技术路线及示例为厂商公开说明，不是 Hyperlume 商用部署或独立测试。博客的 200G 示例及 10–30 米方向均不能当作已量产产品规格。

## 原始来源

https://investors.credosemi.com/news-events/news/news-details/2025/Credo-to-Acquire-Hyperlume-Inc-/default.aspx
https://credosemi.com/blogs/microled-technology-bringing-reliability-longer-reach-and-lower-power-to-high-throughput-ai-fabrics/
https://credosemi.com/blogs/microled-technology-enabling-new-reliable-interconnect-form-factors-for-high-throughput-ai-fabrics/
