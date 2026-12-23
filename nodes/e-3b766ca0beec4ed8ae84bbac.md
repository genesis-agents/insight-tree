---
summary: "UC San Diego、University of Osaka、Hiroshima City University、NTT Access Network Service Systems Laboratories 在 O-RAN Split 7.2 测试床上将商用手机上行 SRS 导出的 CSI 用于 ISAC 传播参数估计；校准 O-RU 接收 RF 链相位偏差。"
source_url: "https://arxiv.org/abs/2612.36860"
title: "UC San Diego 与日本团队验证商用手机/O-RU 的 5G 上行 SRS 感知：有线相位校准显著降低角度误差"
source_type: "原始研究论文预印本（arXiv v1）"
parent: "w-test"
checked_date: "2026-12-23"
event_key: "oran-srs-aoa-tof-cots-arxiv-2612.36860-20261222"
event_date: "2026-12-22"
source_key: "doi:10.48550/arxiv.2612.36860"
id: "e-3b766ca0beec4ed8ae84bbac"
kind: "evidence"
status: "已核实"
tags: ["ISAC", "O-RAN", "5G", "SRS", "CSI", "AoA", "ToF"]
related: ["e-w-6g-ran-ericsson-20261221", "w-ai-ran", "w-world"]
entities: ["tech-isac", "tech-ran"]
updated_at: "2026-12-23"
additional_sources: []
visual: {"layout": "flow", "title": "商用 5G 上行通感测量链", "caption": "依据论文实验设计；相对 ToF 不等于绝对位置。", "items": [{"title": "商用手机", "description": "发射 n77 上行 SRS。"}, {"title": "O-RU 与 Split 7.2", "description": "接收多天线信号，O-DU/CU 导出 CSI。"}, {"title": "有线校准", "description": "补偿不同天线、频率的相位差。"}, {"title": "传播参数估计", "description": "用 2D MUSIC/FFT 估计 AoA、相对 ToF，比较参考测量。"}]}
metrics: [{"label": "AoA MAE（2D MUSIC）", "value": "39.03° → 11.29°", "context": "作者室内、-30° 至 30°，校准前后比较"}, {"label": "AoA MAE（2D FFT）", "value": "46.75° → 11.66°", "context": "同条件校准前后"}, {"label": "相对 ToF 距离 MAE", "value": "2.04 m / 1.58 m", "context": "2D MUSIC / 2D FFT，校准后且距离偏移对齐"}]
dedup_review: {"decision": "new_event", "matched_ids": [], "rationale": "Canonical source/event unique; no semantic candidates or unresolved aliases in current registry."}
ingestion: {"agent": "daily-research", "issue": 28, "base_sha": "6f0982334feea61b63397d0a3e93919bcecb5fc3"}
---

## 核心洞察（研究判断）
研究判断：复用现有 5G 上行导频的关键障碍不只是估计算法，更在 RF 链相位可校准性和 RAN 测量可观测性；可为 6G 通感闭环提前构建真实实验数据。

## 核实事实
n77 频段中心 4.101 GHz、100 MHz 信道、30 kHz 子载波间隔；扩展 srsRAN 从上行 SRS 导出逐天线、逐频率 CSI 至外部分析服务器；通过有线功分器补偿相位偏置，分别用 2D MUSIC、2D FFT 估计 AoA 和相对 ToF。在室内办公环境、-30° 至 30° 内，AoA 平均绝对误差分别从 39.03° 降至 11.29°、46.75° 降至 11.66°；对齐偏移后的相对 ToF 距离 MAE 分别为 2.04 m、1.58 m。

## 验证判据与边界
论文作者测试，非独立复验；ToF 是相对变化并对齐偏移，不是绝对定位精度；室内测试床、不代表商用网络普遍精度、通感标准已冻结或自主控制已闭环。

## 研究机会与验证问题
在不同 O-RU、频段、移动速度、多径及温漂下复验校准稳定性，对比无校准、静态有线校准与在线校准；同时测下行/上行负载对 CSI 导出时效、AoA/ToF 误差及通信吞吐的影响。

## 核实记录
2026-12-23 核对原文 arXiv v1 日期 12-22 11:49 UTC（略超 24 小时，扩展窗口）、作者单位、§1、§3–4；全文 https://arxiv.org/html/2612.36860v1；论文说明有测量数据和复现脚本，本次未访问其他仓库或复现实验。

## 原始来源
https://arxiv.org/abs/2612.36860
