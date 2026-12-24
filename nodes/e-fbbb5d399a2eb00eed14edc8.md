---
event_key: "digital-realty-servicefabric-mcp-20260617"
title: "Digital Realty 发布 ServiceFabric MCP：数据中心资源与互联控制面向 Agent 开放"
parent: "n-autonomy"
source_url: "https://investor.digitalrealty.com/news-releases/news-release-details/digital-realty-launches-servicefabricr-mcp-bringing-ai-native"
event_date: "2026-06-17"
summary: "Digital Realty 发布 ServiceFabric MCP，基于 AIPx 及策略/编排机制，提供代理可调用的 connectivity design、provisioning、API 接口，覆盖平台及第三方800多个数据中心。"
source_type: "企业或机构官方发布"
checked_date: "2026-12-24"
source_key: "url:https://investor.digitalrealty.com/news-releases/news-release-details/digital-realty-launches-servicefabricr-mcp-bringing-ai-native"
id: "e-fbbb5d399a2eb00eed14edc8"
kind: "evidence"
status: "已核实"
tags: ["Digital Realty", "ServiceFabric MCP", "MCP", "AIPx"]
related: ["n-bus", "n-wa"]
entities: []
updated_at: "2026-12-24"
additional_sources: []
metrics: []
ontology_review: {"entities": [{"key": "dr", "mention": "Digital Realty", "verification": "官方投资人公告明确其数据中心运营商和 ServiceFabric 发布者身份。", "candidate": {"name": "Digital Realty", "type": "organization", "aliases": [], "distinct_from": {}}}, {"key": "sf", "mention": "ServiceFabric MCP", "verification": "公告明确该控制接口产品提供 AI-native programmable controls。", "candidate": {"name": "Digital Realty ServiceFabric MCP", "type": "product", "aliases": ["ServiceFabric MCP"], "distinct_from": {}}}, {"key": "mcp", "mention": "MCP", "verification": "公告说明 Model Context Protocol 作为 Agent 与基础设施的标准化接口。", "candidate": {"name": "Model Context Protocol", "type": "standard", "aliases": ["MCP"], "distinct_from": {}}}, {"key": "aipx", "mention": "AIPx", "verification": "原文明确 AIPx 是该控制面的底层架构与私有互联机制。", "candidate": {"name": "AI Private Exchange", "type": "technology", "aliases": ["AIPx"], "distinct_from": {}}}], "relations": [{"subject": "sf", "predicate": "implements", "object": "mcp", "statement": "ServiceFabric MCP 使用 Model Context Protocol 提供 Agent 访问控制面", "boundary": "已发布且内部验证；客户范围未独立核实", "verification": "原文 公告导语及 four capability areas 明确支持该主体、客体、方向及限定技术动作；不是仅凭共现或推断因果。", "semantics": {"subject_role": "product", "object_role": "standard", "mode": "documented_operation", "source_locator": "公告导语及 four capability areas", "predicate_reason": "原文明确记载 ServiceFabric MCP 使用 Model Context Protocol 提供 Agent 访问控制面；按该事件真实语义使用 implements，不把规划、合作共现或性能声明泛化成商用事实。"}}], "trend_candidates": [], "no_relation_reason": ""}
dedup_review: {"decision": "new_event", "matched_ids": [], "rationale": "Canonical source/event unique; no semantic candidates or unresolved aliases in current registry."}
ingestion: {"agent": "daily-research", "issue": 112, "base_sha": "1f0fb5cf6b53bc8f17d5fa54b6a68316fce0764c"}
---

## 核心洞察（研究判断）
面向 Agent 的基础设施 API 从逻辑网络扩展至数据中心物理资源与跨站连接。

## 核实事实
官方明确内部基础设施和AI工作负荷正在运行验证，合作客户落地仍需核实，列出控制能力和平台范围。

## 验证判据与边界
800+为平台覆盖范围，不是800站点完成MCP部署或生产测试；独立实际客户与 SLA 尚缺。

## 研究机会与验证问题
定义 Agent 意图到可执行服务、权限授权、幂等、交易回滚、跨供应商 SLA 与反馈。

## 核实记录
2026-12-24 重新打开原始公开页面，核对发布日期 2026-06-17、发布主体、技术事实和成熟程度；对照当前 registry 进行来源/事件及语义去重。

## 原始来源
https://investor.digitalrealty.com/news-releases/news-release-details/digital-realty-launches-servicefabricr-mcp-bringing-ai-native
