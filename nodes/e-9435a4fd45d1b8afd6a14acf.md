---
title: "IEEE SA 标准委员会批准 IEEE 802.3dj-2026：1.6 Tb/s 以太网 MAC 与 200G/400G/800G/1.6T 物理层"
source_type: "标准组织官方标准页"
checked_date: "2026-12-25"
source_url: "https://standards.ieee.org/ieee/802.3dj/11115/"
event_key: "ieee-802.3dj-2026-standard-approved-20261209"
parent: "n-scaleout"
summary: "IEEE SA 标准委员会于 2026-12-09 批准 IEEE 802.3dj-2026（以太网第 13 号修正案），新增 1.6 Tb/s 的 MAC 参数，以及 200 Gb/s、400 Gb/s、800 Gb/s、1.6 Tb/s 的物理层与管理参数；标准页状态为 Active Standard。"
event_date: "2026-12-09"
source_key: "url:https://standards.ieee.org/ieee/802.3dj/11115"
id: "e-9435a4fd45d1b8afd6a14acf"
kind: "evidence"
status: "已核实"
tags: ["IEEE 802.3dj", "1.6T 以太网", "以太网标准", "Scale-out"]
related: ["n-fabric", "o-dci"]
entities: []
updated_at: "2026-12-25"
additional_sources: []
metrics: [{"label": "标准批准日期", "value": "2026-12-09", "context": "IEEE SA Standards Board，官方标准页"}, {"label": "速率范围", "value": "MAC 1.6 Tb/s；PHY 200G/400G/800G/1.6T", "context": "官方标准标题"}]
ontology_review: {"entities": [{"key": "ieeesa", "mention": "IEEE SA", "verification": "官方标准页由 IEEE Standards Association 发布，明确其标准委员会（Standards Board）批准本修正案，为标准制定组织本身。", "candidate": {"name": "IEEE Standards Association", "type": "organization", "aliases": ["IEEE SA"], "distinct_from": {}}}, {"key": "std3dj", "mention": "IEEE 802.3dj", "verification": "官方标准页标题与编号 IEEE 802.3dj-2026 明确其为以太网第 13 号修正案，状态 Active Standard。", "candidate": {"name": "IEEE 802.3dj", "type": "standard", "aliases": ["IEEE 802.3dj-2026", "802.3dj"], "distinct_from": {}}}, {"key": "ethernet", "mention": "以太网", "verification": "标准页明确本修正案修正 IEEE Std 802.3 以太网标准并定义 1.6 Tb/s MAC 参数。", "candidate": {"name": "Ethernet", "type": "technology", "aliases": ["以太网"], "distinct_from": {}}}], "relations": [{"subject": "ieeesa", "predicate": "publishes", "object": "std3dj", "statement": "IEEE SA 标准委员会批准并发布 IEEE 802.3dj-2026 为现行标准。", "boundary": "限标准批准与状态，不含产品符合性或互通测试。", "verification": "标准页显示 Board Approval 2026-12-09、状态 Active Standard；邮件原文 The IEEE SA Standards Board approved the following item at its meeting today。", "semantics": {"subject_role": "organization", "object_role": "standard", "mode": "publication", "source_locator": "IEEE SA 标准页 Board Approval 与 Status 字段；B400G 邮件 msg02026 正文", "predicate_reason": "主体为标准组织，客体为其批准生效的正式标准而非草案，符合 publishes 的正式规范发布定义。"}}], "trend_candidates": [], "no_relation_reason": ""}
dedup_review: {"decision": "new_event", "matched_ids": [], "rationale": "Canonical source/event unique; no semantic candidates or unresolved aliases in current registry."}
ingestion: {"agent": "daily-research", "issue": 168, "base_sha": "e16a53c231bffe0fb28ed857b0d680b28c64455d"}
---

## 核心洞察（研究判断）
研究判断：1.6T 以太网的 MAC 与 200G 级物理层进入正式标准，AI 集群 Scale-out 网络的 1.6T 端口从厂商预标准实现转向可按标准互通验证。

## 核实事实
IEEE SA 官方标准页显示：标题为 Ethernet Amendment 13: Media Access Control Parameters for 1.6 Tb/s and Physical Layers and Management Parameters for 200 Gb/s, 400 Gb/s, 800 Gb/s, and 1.6 Tb/s Operation；Board Approval 2026-12-09，PAR Approval 2022-12-03；修正 IEEE Std 802.3-2022，新增 Clause 174 至 Clause 187 与 Annex 174A 至 Annex 186A；状态 Active Standard。P802.3dj 任务组主席 John D'Ambrosia 于 2026-12-09 在 802.3 B400G 邮件列表转告 802.3 工作组主席 David Law 的通知：标准委员会当日会议批准该标准。

## 验证判据与边界
标准页与公告邮件均未给出每通道信令速率、具体 PHY 名称和投票数据；本条不据此推断 200G/lane 的具体实现、产品互通或部署时间。“批准”不等于 IEEE Xplore 正式出版日期。

## 研究机会与验证问题
可验证问题：首批宣称符合 802.3dj 的交换芯片、光模块的互通测试结果何时公开？预标准 1.6T 产品与正式条款之间有哪些需要固件或硬件变更的差异？

## 核实记录
2026-12-25 打开 IEEE SA 官方标准页（standards.ieee.org/ieee/802.3dj/11115/）核对标题、状态、批准日期、PAR 日期与修订范围；另打开 ieee802.org B400G 邮件归档 msg02026 核对发件人与发送时间 2026-12-09 09:48 -0500。与 registry 比对未见 802.3dj 条目，为独立事件。

## 原始来源
https://standards.ieee.org/ieee/802.3dj/11115/
