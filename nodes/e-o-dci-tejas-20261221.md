---
id: "e-o-dci-tejas-20261221"
parent: "o-dci-100t"
kind: "evidence"
title: "Tejas 为 PowerTel 开通超过 7 Tbps 长途 DCI 链路"
status: "已核实"
tags: ["DCI", "DWDM", "相干传输"]
related: ["n-wa", "o-coherent"]
source_key: "url:https://www.tejasnetworks.com/press-and-news/tejas-networks-successfully-delivers-a-multi-terabit-long-haul-dwdm-link-to-powertel-for-data-center-interconnectivity-dci/"
source_url: "https://www.tejasnetworks.com/press-and-news/tejas-networks-successfully-delivers-a-multi-terabit-long-haul-dwdm-link-to-powertel-for-data-center-interconnectivity-dci/"
source_type: "厂商官方新闻稿"
event_date: "2026-12-21"
checked_date: "2026-12-22"
updated_at: "2026-12-22"
summary: "Tejas Networks 官方稿称其在印度两座一级城市间为 PowerTel 开通超过 7 Tbps 相干 DWDM 长途 DCI 链路，部署 100 多套 TJ1600 OTN/DWDM 系统与多条 400G/800G 波长，采用 alien wavelength。"
event_key: "tejas-powertel-long-haul-dci-link-20261221"
entities: ["org-tejas", "org-powertel", "tech-dci", "tech-dwdm"]
visual: {"layout": "flow", "title": "长途相干 DWDM 数据中心互联", "items": [{"title": "印度城市 A", "description": "数据中心 / 业务端点"}, {"title": "相干 DWDM 长途链路", "description": "TJ1600 OTN/DWDM 系统，多条 400G/800G 波长"}, {"title": "印度城市 B", "description": "异地数据中心 / 业务端点"}], "caption": "根据厂商发布的链路描述绘制示意；不映射未公开城市名、距离、拓扑或利用率。"}
metrics: [{"label": "链路容量", "value": ">7 Tbps", "context": "厂商公开披露；容量口径非实时吞吐"}, {"label": "系统部署", "value": "100+ 套", "context": "TJ1600 OTN/DWDM 系统，厂商披露"}, {"label": "相关波长", "value": "400G / 800G", "context": "多条业务波长，未推定单链路总利用率"}]
additional_sources: []
dedup_review: {"decision": "baseline_reviewed", "matched_ids": [], "rationale": "对既有节点检查了规范化信源及事件标识，未发现硬重复；保留原有证据与历史。"}
---

# Tejas 为 PowerTel 开通超过 7 Tbps 长途 DCI 链路

## 核心洞察（研究判断）

相干 DCI 的演进体现现有光层资源与高速波长升级的结合；alien wavelength 提供跨系统利用光纤资源的一条路径。

## 核实事实

Tejas Networks 官方新闻稿（2026-12-21 发布）称：其在印度两座一级城市间为 PowerTel 开通超过 7 Tbps 的相干 DWDM 长途数据中心互联（DCI）链路，部署 100 多套 TJ1600 OTN/DWDM 系统与多条 400G/800G 波长，采用 alien wavelength 技术，服务云计算与 AI 训练负载。

## 验证判据与边界

已核实的是厂商官方披露的开通事件与部署规模；7 Tbps 为链路容量口径，实际利用率、时延与成本未披露。事件发生在印度，作为城际 DCI 规模化部署的非北美对比证据收录。

## 原始来源

- [Tejas 为 PowerTel 开通超过 7 Tbps 长途 DCI 链路](https://www.tejasnetworks.com/press-and-news/tejas-networks-successfully-delivers-a-multi-terabit-long-haul-dwdm-link-to-powertel-for-data-center-interconnectivity-dci/)
- 来源日期：2026-12-21
- 核实日期：2026-12-22

## 父节点

- [跨数据中心光互联](o-dci.md)

## 关联节点

- [跨集群与跨地域 AI 网络](n-wa.md)
- [相干光与 oDSP 演进](o-coherent.md)

## 研究机会与验证问题

核实距离、光纤路由、频谱占用、每波长 OSNR 及实际业务负载，再比较系统互操作和扩容成本。
