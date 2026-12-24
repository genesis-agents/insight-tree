---
id: "sec-connectivity"
parent: "security"
kind: "domain"
title: "通信与连接安全"
status: "结构"
tags: ["PQC", "TLS", "IPsec", "Network security"]
related: ["e-01b1c0fbc69f68fb5e90d0d5", "wireless", "network"]
source_key: ""
source_url: ""
source_type: ""
event_date: ""
checked_date: "2026-12-24"
updated_at: "2026-12-24"
summary: "研究无线、光、IP/云网及跨组织/跨域通信连接中的密码迁移、协议安全、可信接入和互操作验证。"
entities: []
---

# 通信与连接安全

## 节点定义 / 研究内容

研究无线、光、IP/云网及跨组织/跨域通信连接中的密码迁移、协议安全、可信接入和互操作验证。

## 结构演进判断（分类依据，非已证实趋势）

SASE WAN、云端 TLS 以及跨运营商漫游接口均出现实际 PQC 迁移或验证线索，体现跨通信领域的长期机制研究，而不仅是单一网络性能指标。

## 研究范围与边界

重点是协议、连接、密钥及跨域互信；AI Agent 运行时、应用攻击面检测和执行权限归另一领域。现有通信控制面、物理层节点不迁移。

## 可验证研究问题

- 如何量化混合密钥协商的时延、密钥和证书开销并维持逐步迁移互通？
- 在跨运营商与跨云接入中如何验证密码敏捷、密钥生命周期和可信边界？

## 结构原始证据（来源直接支持的事实）

- [Cloudflare · 2026-02-23](https://www.cloudflare.com/press/press-releases/2026/cloudflare-becomes-the-first-and-only-sase-platform-to-support-modern-post/)：Cloudflare 宣布为 IPsec WAN 及 Cloudflare One Appliance 增加后量子加密，使 SASE 涉及的主要网络连接配置覆盖 PQC；厂商公开披露，不是所有部署的独立验证。
- [Google Cloud · 2026-08-11](https://cloud.google.com/blog/products/identity-security/pqc-in-plaintext-google-clouds-post-quantum-cryptography-roadmap)：Google Cloud 更新 2029 年 PQC 就绪目标；官方披露公开 API 端点已实施混合 ML-KEM，应用与代理负载均衡可选择开启 TLS 1.3 X25519MLKEM768。路线图目标不等于已完成迁移。
- [Ericsson / Telefónica Germany · 2026-11-17](https://www.ericsson.com/en/press-releases/3/2026/ericsson-and-telefonica-germany-achieve-interoperable-quantum-safe-5g-roaming)：2026-12-21 公告披露 11-17 的德国实验室 5G 漫游 SEPP PoC，在 N32 接口实现混合后量子 TLS 并验证与传统加密互通。非北美对照；非现网商用。

## 父节点

- [网络安全](security.md)

## 关联节点

- [Ericsson 与 Telefónica Germany 完成量子安全 5G 漫游 PoC：SEPP 混合后量子 TLS 与传统加密互通](e-01b1c0fbc69f68fb5e90d0d5.md)
- [无线通信](wireless.md)
- [网络通信](network.md)
