---
title: "后量子 OpenID Connect 测量：混合密钥协商每握手加 2.3 KB，ML-DSA-65 证书链多一个往返"
source_url: "https://arxiv.org/html/2612.40065"
summary: "论文在五台机器上测量 OpenID Connect 后量子迁移三层成本：混合 ML-KEM 密钥协商每 TLS 1.3 握手增加约 2.3 KB 与 43–267 微秒 CPU；ML-DSA-44 ID Token 为 ES256 的 5.9 倍，全后量子配置登录端到端增加 1.5–9.3 毫秒；ML-DSA-65 与 ML-DSA-87 证书链超过 TCP 初始拥塞窗口，每连接多一个往返，ML-DSA-65 ID Token 超过 4,096 字节 cookie 上限。"
parent: "sec-pqc"
source_type: "原始论文预印本（arXiv）"
event_key: "post-quantum-openid-connect-measurement-arxiv-2612-40065-20261224"
event_date: "2026-12-24"
checked_date: "2027-01-01"
source_key: "url:https://arxiv.org/html/2612.40065"
id: "e-4d2d95472fcbd01efeba45ac"
kind: "evidence"
status: "已核实"
tags: ["OpenID Connect", "ML-DSA", "ML-KEM", "后量子密码", "TLS 1.3"]
related: []
entities: ["tech-16e7fcb5f951c374", "tech-919975ec4001295d"]
updated_at: "2027-01-01"
additional_sources: []
metrics: [{"label": "混合密钥协商握手增量", "value": "约 2.3 KB，CPU 43–267 微秒", "context": "论文五机自测，TLS 1.3 握手，2026-12-24"}, {"label": "全后量子登录端到端增量", "value": "1.5–9.3 毫秒（对 ES256）", "context": "ML-DSA-44 配置，论文自测"}]
ontology_review: {"entities": [{"key": "oidc", "mention": "OpenID Connect", "verification": "论文研究对象为 OpenID Connect 授权码流程的后量子迁移，标题与摘要明确。", "candidate": {"name": "OpenID Connect", "type": "standard", "aliases": ["OIDC"], "distinct_from": {}}}, {"key": "mldsa", "mention": "ML-DSA", "verification": "论文测量 ML-DSA 令牌签名与证书成本，ML-DSA 为 FIPS 204 签名算法。", "canonical_id": "tech-919975ec4001295d"}, {"key": "mlkem", "mention": "ML-KEM", "verification": "论文混合密钥协商使用 X25519MLKEM768，ML-KEM 为 FIPS 203 密钥封装机制。", "canonical_id": "tech-16e7fcb5f951c374"}], "relations": [], "trend_candidates": [], "no_relation_reason": "论文是迁移成本测量而非已部署采用：OpenID Connect 尚未在生产中采用 ML-DSA，原文关系为待选参数集的实验对照，用 uses 会误写为已落实部署，故不建方向性关系。"}
dedup_review: {"decision": "new_event", "matched_ids": ["e-1173d7fe8c68146d7c3ddcad", "e-8b343e94deb09ffab4bc23eb"], "rationale": "近邻为量子计算平台后量子迁移实测与 5G NR-V2X 后量子签名开销评估；本条测量 OpenID Connect 令牌、TLS 握手与授权码流程三层成本，协议对象、机制与来源均不同，是独立事件。"}
ingestion: {"agent": "star-digest", "issue": 404, "base_sha": "9fd8210ec0ef08228b55ed0d5edd96a34f54f0a6"}
---

## 核心洞察（研究判断）
身份协议后量子迁移的瓶颈在字节而非算力：令牌与证书链尺寸先撞上 cookie 与 TCP 初始窗口等硬上限，参数集选择成为部署决策而非纯密码学决策。

## 核实事实
摘要载明：七种配置从经典 RS256/ES256 到全后量子 ML-DSA-65 加 X25519MLKEM768；混合密钥协商加约 2.3 KB、CPU 增 17–31%；ML-DSA-44 签名慢 15–23 倍、验证慢 1.25–1.74 倍；60 毫秒移动链路模型下大证书链约加 150 毫秒登录延迟；平台 OpenSSL 构建差异可使基准偏差达一个数量级。

## 验证判据与边界
arXiv 预印本作者自测，固定工具链与回环/模型化 WAN 条件；非生产身份系统实测，参数集选择与混合/纯后量子之争在 OpenID Foundation 内未定。

## 研究机会与验证问题
后续核查 OpenID Foundation 对 ML-DSA 参数集与混合签名的最终建议，以及主流 JOSE 库对未知 JWK 的处理修复进度。

## 核实记录
2027-01-01 打开 arXiv 全文核对日期 2026-12-24、摘要数字与方法节五机配置；registry 无 2612.40065 既有节点。

## 原始来源
https://arxiv.org/html/2612.40065
