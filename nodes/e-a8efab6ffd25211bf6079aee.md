---
parent: "w-arch"
title: "AST SpaceMobile 2026 年三季度：仍无商用服务，目标年底前实现间歇性全国覆盖，三颗卫星待 SpaceX 确认发射日期"
event_key: "ast-spacemobile-q3-2026-results-20261109"
source_type: "SEC 8-K 附件（业绩新闻稿）"
event_date: "2026-11-09"
checked_date: "2026-12-25"
summary: "AST SpaceMobile 于 2026-11-09 公布 2026 年三季度业绩：目标 2026 年底前在美国等主要市场激活间歇性全国卫星直连服务，力争 2027 年中约 45 颗 BlueBird 卫星在轨；BlueBird 14–16 于 2026 年 9 月运抵卡纳维拉尔角，仍在等待 SpaceX 确认发射日期；前九个月资本开支约 11.5 亿美元，维持 1.5–2.0 亿美元收入指引。"
source_url: "https://www.sec.gov/Archives/edgar/data/0001780312/000119312526453758/asts-ex99_1.htm"
source_key: "url:https://sec.gov/Archives/edgar/data/0001780312/000119312526453758/asts-ex99_1.htm"
id: "e-a8efab6ffd25211bf6079aee"
kind: "evidence"
status: "已核实"
tags: ["AST SpaceMobile", "卫星直连", "BlueBird", "SpaceX"]
related: ["w-spectrum"]
entities: ["org-d78c885f62110165", "tech-523964194daadaf3"]
updated_at: "2026-12-25"
additional_sources: []
metrics: []
ontology_review: {"entities": [{"key": "ast", "mention": "AST SpaceMobile", "verification": "8-K 附件由 AST SpaceMobile, Inc. 发布，陈述其自身服务、卫星与财务状况。", "canonical_id": "org-d78c885f62110165"}, {"key": "d2d", "mention": "卫星直连", "verification": "附件所述 BlueBird 星座为面向普通手机的天基蜂窝宽带，即卫星直连手机服务，与既有 Direct-to-device satellite connectivity 概念一致。", "canonical_id": "tech-523964194daadaf3"}, {"key": "spx", "mention": "SpaceX", "verification": "附件称 BlueBird 14–16 等待 SpaceX 确认发射日期，SpaceX 为其发射服务提供方。", "candidate": {"name": "SpaceX", "type": "organization", "aliases": ["Space Exploration Technologies"], "distinct_from": {}}}], "relations": [], "trend_candidates": [], "no_relation_reason": "原文仅说明卫星等待 SpaceX 确认发射日期和服务目标，没有明确的研发、实现或采用关系；把“等待发射”写成依赖关系会超出原文，因此不建立方向性关系。"}
dedup_review: {"decision": "new_event", "matched_ids": ["e-8978553a8ccbe4bd38c91713"], "rationale": "本条是 AST SpaceMobile 2026-11-09 的三季度业绩披露（服务目标、卫星数量、发射状态、资本开支）；e-8978553a 是 2026-12-21 美国三家运营商合资企业选定 AST 为卫星直连伙伴的合作公告，发布主体、事件类型与日期均不同，为独立事件。"}
ingestion: {"agent": "claude-market-signals", "issue": 203, "base_sha": "c09e94269acdb9d94bd5e20c986c87a9e6058a89"}
---

## 核心洞察（研究判断）
研究判断：卫星直连在资本投入与运营商背书持续加码的同时，服务上线仍停留在"间歇性覆盖"目标并受发射节奏制约，期望与交付之间的落差正在显现。

## 核实事实
附件原文："Nationwide intermittent service activation in the United States and other key markets before year-end 2026"；"initial, intermittent nationwide coverage expected in key markets by year-end 2026"；"Targeting approximately 45 BlueBird satellites in orbit by middle 2027"；BlueBird 14–16 "shipped to Cape Canaveral in September 2026 awaiting SpaceX launch date confirmation"；现金流量表前九个月购置物业设备 1,154,196 千美元；三季度收入 42,321 千美元；"Remain on target to achieve revenue guidance of $150.0 million to $200.0 million"。

## 验证判据与边界
附件本身不包含此前的服务时间目标，本条不据此单独认定"推迟"；仅记录截至 2026-11-09 仍无商用服务、服务目标为年底前"间歇性"覆盖及发射等待状态。收入多来自合同与政府业务，不等于用户服务收入。

## 研究机会与验证问题
可验证问题：年底前间歇性服务是否如期激活？BlueBird 14–16 何时发射？2027 年中 45 颗在轨目标是否达成？

## 核实记录
2026-12-25 打开 SEC EDGAR 上 AST SpaceMobile 8-K 附件 99.1，核对服务目标、卫星数量目标、发射状态、资本开支与收入指引原文；与 registry 中 2026-12-21 运营商合资企业选定 AST 的事件不同，为独立事件。

## 原始来源
https://www.sec.gov/Archives/edgar/data/0001780312/000119312526453758/asts-ex99_1.htm
