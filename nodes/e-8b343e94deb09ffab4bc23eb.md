---
parent: "sec-pqc"
summary: "2026-12-24 提交的 arXiv 论文记录一个运行于托管云、使用 IBM Quantum 硬件的小型平台的部分后量子迁移。审计发现存储 API 密钥可由公开 JWT 头派生密钥解密、结果证书可伪造；修复为保险库主密钥加每用户 HKDF 子密钥的 AES-256-GCM，以及服务器自读事实上的 ML-DSA-65 证明，可由任意 FIPS 204 实现校验。远程就绪测量区分服务器支持与连接实际使用：单消息探针发现平台依赖的六个端点全部选择 X25519MLKEM768，12 次完成 TLS 1.3 握手中 11 次使用该混合组，平台自身出站连接的开源边缘运行时仅协商 X25519。"
source_url: "https://arxiv.org/abs/2612.41225"
event_key: "pqc-migration-deployed-quantum-platform-ml-dsa-attestation-20261224"
title: "已部署量子计算平台的后量子迁移实测：ML-DSA-65 证明与远程就绪探针，六个依赖端点全部协商 X25519MLKEM768"
event_date: "2026-12-24"
source_type: "arXiv 预印本论文"
checked_date: "2026-12-25"
source_key: "url:https://arxiv.org/abs/2612.41225"
id: "e-8b343e94deb09ffab4bc23eb"
kind: "evidence"
status: "已核实"
tags: ["后量子密码", "ML-DSA", "ML-KEM", "TLS 1.3", "X25519MLKEM768", "TLS"]
related: ["sec-connectivity"]
entities: ["tech-16e7fcb5f951c374", "tech-786b8dee6cdbe805", "tech-96dffd307f7b4bcc"]
updated_at: "2026-12-25"
additional_sources: []
metrics: [{"label": "混合密钥交换协商", "value": "11/12 次 TLS 1.3 握手使用 X25519MLKEM768", "context": "六个依赖端点单消息探针全部选择该组，作者自报"}, {"label": "ML-DSA 验证耗时", "value": "中位 2.5–5.4 ms", "context": "纯 JavaScript，一台笔记本三次运行，Ed25519 的 1.1–1.6 倍"}]
ontology_review: {"entities": [{"key": "pqc", "mention": "后量子密码", "verification": "原文标题与摘要明确该工作为已部署平台向 ML-KEM/ML-DSA 标准的后量子迁移，与字典后量子密码概念一致。", "canonical_id": "tech-786b8dee6cdbe805"}, {"key": "mldsa", "mention": "ML-DSA-65", "verification": "摘要明确 ML-DSA-65 用于服务器自读事实的证明，属 FIPS 204 后量子签名算法。", "candidate": {"name": "ML-DSA", "type": "technology", "aliases": ["ML-DSA-65"], "distinct_from": {"tech-16e7fcb5f951c374": "ML-KEM 是密钥封装机制，ML-DSA 是数字签名算法，功能与标准不同。"}}}, {"key": "mlkem", "mention": "ML-KEM", "verification": "摘要明确 X25519MLKEM768 为 TLS 1.3 混合密钥交换组，含 ML-KEM 组件，与字典 ML-KEM 一致。", "canonical_id": "tech-16e7fcb5f951c374"}, {"key": "tls", "mention": "TLS", "verification": "摘要明确就绪测量对象为 TLS 1.3 握手实际协商的密钥交换组，与字典 TLS 一致。", "canonical_id": "tech-96dffd307f7b4bcc"}, {"key": "fips204", "mention": "FIPS 204", "verification": "摘要明确 ML-DSA 由 FIPS 204 标准化，证明可由任意 FIPS 204 实现校验。", "candidate": {"name": "FIPS 204", "type": "standard", "aliases": [], "distinct_from": {}}}], "relations": [{"subject": "mldsa", "predicate": "implements", "object": "fips204", "statement": "该平台的 ML-DSA-65 证明实现 FIPS 204 签名标准，可由任意 FIPS 204 实现校验。", "boundary": "限合成记录走通的生产代码路径，尚无真实硬件任务签名。", "verification": "摘要明确 ML-DSA-65 attestations checkable by any FIPS 204 implementation。", "semantics": {"subject_role": "technical_mechanism", "object_role": "standard", "mode": "documented_operation", "source_locator": "arXiv 摘要迁移修复句", "predicate_reason": "原文证明该签名机制按 FIPS 204 标准实际运行并可互校验，故用 implements 而非泛化关联。"}}], "trend_candidates": [], "no_relation_reason": ""}
dedup_review: {"decision": "new_event", "matched_ids": ["e-5ccd64236276a6b86dfb6baf"], "rationale": "e-5ccd64236276a6b86dfb6baf 为 PQC 迁移工具真值台对 16 个服务的清单识别实测；e-01b1c0fbc69f68fb5e90d0d5 为 Ericsson 与 Telefónica Germany 量子安全 5G 漫游 PoC；e-5de8a6bf156e00477e08eb74 为 Cloudflare 后量子扩展至 WAN IPsec。本条为已部署量子计算平台自身的密钥存储修复、ML-DSA-65 证明与远程就绪探针，主体、机制与事件均不同，为独立事件。"}
ingestion: {"agent": "star-digest", "issue": 185, "base_sha": "d96ff9450298c7a5784dcb47c93e700472ed0529"}
---

## 核心洞察（研究判断）
研究判断：后量子就绪的真实缺口常在自身出站连接与密钥存储等边缘环节，服务器支持与连接实际协商必须分开测量。

## 核实事实
纯 JavaScript 验证证明中位耗时 2.5–5.4 ms，为 Ed25519 的 1.1–1.6 倍；签名耗时 8–13 倍、每结果一次。代码与数据随论文发布。

## 验证判据与边界
预印本作者自报，小型单一平台；ML-DSA 证明路径仅以合成记录走通生产代码，尚无真实硬件任务的签名证明，签名只证明服务器记录而非计算正确性；公钥认证全程仍为经典算法。作者机构在摘要页未披露。

## 研究机会与验证问题
可验证问题：边缘运行时升级混合密钥交换后，六个端点的实际协商率与握手时延如何变化？

## 核实记录
2026-12-25 打开 arXiv 原始摘要页核对提交日期 2026-12-24、迁移机制与全部测量数字，并与 registry 比对，该事件未入树；与既有 PQC 工具真值台实测为不同主体与事件。

## 原始来源
https://arxiv.org/abs/2612.41225
