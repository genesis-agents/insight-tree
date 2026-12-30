---
event_key: "aviatrix-fabric-10-2-mlkem1024-20261222"
checked_date: "2026-12-29"
parent: "sec-pqc"
event_date: "2026-12-22"
summary: "Aviatrix Cloud Native Security Fabric 10.2 于 2026-12-22 可用（12-15 宣布），在云内、云间与云到边缘连接上默认开启混合后量子密钥交换：ML-KEM-1024 与经典密钥交换并行，应用无需改动。"
source_url: "https://aviatrix.ai/newsroom/press-release/aviatrix-cloud-native-security-fabric-10-2/"
source_type: "厂商官方新闻稿（Aviatrix）"
title: "Aviatrix Cloud Native Security Fabric 10.2 默认开启混合 ML-KEM-1024 后量子密钥交换"
source_key: "url:https://aviatrix.ai/newsroom/press-release/aviatrix-cloud-native-security-fabric-10-2"
id: "e-bc0c70d58eaaf4d898fe71c9"
kind: "evidence"
status: "已核实"
tags: ["Aviatrix", "ML-KEM-1024", "Cloud Native Security Fabric"]
related: []
entities: ["tech-16e7fcb5f951c374"]
updated_at: "2026-12-29"
additional_sources: []
metrics: []
ontology_review: {"entities": [{"key": "aviatrix", "mention": "Aviatrix", "verification": "原文发布方为 Aviatrix，宣布其 Cloud Native Security Fabric 10.2。", "candidate": {"name": "Aviatrix", "type": "organization", "aliases": ["Aviatrix"], "distinct_from": {}}}, {"key": "fabric", "mention": "Cloud Native Security Fabric", "verification": "原文称该平台控制工作负载出入连接并加密每条连接，10.2 加密升级为后量子。该身份与角色均由本条一手来源原文直接支持，非仅凭名称推断。", "candidate": {"name": "Aviatrix Cloud Native Security Fabric", "type": "product", "aliases": ["Aviatrix Cloud Native Security Fabric", "Cloud Native Security Fabric"], "distinct_from": {}}}, {"key": "ml-kem", "mention": "ML-KEM", "verification": "原文称 10.2 采用 ML-KEM-1024 与经典密钥交换的混合方式，默认开启。该身份与角色均由本条一手来源原文直接支持，非仅凭名称推断。", "canonical_id": "tech-16e7fcb5f951c374"}], "relations": [{"subject": "aviatrix", "predicate": "develops", "object": "fabric", "statement": "Aviatrix 研发 Cloud Native Security Fabric 并发布 10.2 版。", "boundary": "限原文产品与版本。", "verification": "原文为 Aviatrix 官方发布其平台 10.2 版的新闻稿。", "semantics": {"subject_role": "developer", "object_role": "product", "mode": "development", "source_locator": "Section: 标题与首段", "predicate_reason": "原文明确组织研发并发布自有产品，故用 develops。"}}, {"subject": "fabric", "predicate": "implements", "object": "ml-kem", "statement": "Cloud Native Security Fabric 10.2 实现 ML-KEM-1024 混合后量子密钥交换并默认开启。", "boundary": "限密钥交换环节，认证仍用现有方法；合作伙伴连接为计划项。", "verification": "原文 ENCRYPT 节明确 hybrid key exchange、ML-KEM-1024、on by default。", "semantics": {"subject_role": "software", "object_role": "technical_mechanism", "mode": "production", "source_locator": "Section: ENCRYPT 节", "predicate_reason": "原文是产品实现具体密码机制，故用 implements。"}}], "trend_candidates": [], "no_relation_reason": ""}
dedup_review: {"decision": "new_event", "matched_ids": [], "rationale": "Canonical source/event unique; no semantic candidates or unresolved aliases in current registry."}
ingestion: {"agent": "star-digest", "issue": 299, "base_sha": "a735dbcd4f789e7990a6a846337232f78a7a63b3"}
---

## 核心洞察（研究判断）
PQC 迁移从应用逐个改造转为网络层默认开启，工作负载侧密钥交换成为云网络平台的标配能力。

## 核实事实
保护覆盖密钥交换环节，认证仍用现有方法；连接被标记 Quantum Safe 以便核查覆盖范围；软件运行于客户自有云账户（AWS/Azure/Google/Oracle/Equinix/Megaport 含 Gov Clouds），无硬件要求；厂商称其加密已承载某 Fortune 50 客户 400 Gbps 生产流量。

## 验证判据与边界
厂商新闻稿口径，400 Gbps 为厂商自述；合作伙伴与远程用户连接为计划项；可用日期为厂商宣布的 12-22。

## 研究机会与验证问题
后续核查 10.2 实际升级率、ML-KEM 握手性能开销与认证环节的 PQC 路线图。

## 核实记录
2026-12-29 打开 Aviatrix 官网新闻稿原文核对宣布/可用日期、ML-KEM-1024 与默认开启表述；registry 无 Aviatrix 既有节点。

## 原始来源
https://aviatrix.ai/newsroom/press-release/aviatrix-cloud-native-security-fabric-10-2/
