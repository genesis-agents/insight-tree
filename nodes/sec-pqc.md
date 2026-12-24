---
id: "sec-pqc"
parent: "sec-connectivity"
kind: "branch"
title: "后量子密码与安全协议演进"
status: "结构"
tags: ["PQC", "ML-KEM", "TLS", "SEPP", "IPsec"]
related: ["e-01b1c0fbc69f68fb5e90d0d5", "w-arch"]
source_key: ""
source_url: ""
source_type: ""
event_date: ""
checked_date: "2026-12-24"
updated_at: "2026-12-24"
summary: "研究 PQC 混合密钥交换、密码敏捷、TLS/IPsec 等协议演进及通信网络跨组织链路迁移。"
entities: []
---

# 后量子密码与安全协议演进

## 节点定义 / 研究内容

研究 PQC 混合密钥交换、密码敏捷、TLS/IPsec 等协议演进及通信网络跨组织链路迁移。

## 结构演进判断（分类依据，非已证实趋势）

云、SASE WAN 与运营商漫游出现不同的 PQC 协议切入点，需专门比较标准符合性、渐进式迁移与互通机制。

## 研究范围与边界

不将量子计算、量子密钥分发、加密路线图与真实 PQC 互通试验混为一谈；不等同于一般身份管理或转发性能。

## 可验证研究问题

- PQC 与传统加密如何实现不同迁移阶段的跨域互通？
- 不同链路上的混合密钥交换给时延、报文尺寸、计算成本带来什么可测变化？

## 结构原始证据（来源直接支持的事实）

- [Cloudflare · 2026-02-23](https://www.cloudflare.com/press/press-releases/2026/cloudflare-becomes-the-first-and-only-sase-platform-to-support-modern-post/)：Cloudflare 宣布为 IPsec WAN 及 Cloudflare One Appliance 增加后量子加密，使 SASE 涉及的主要网络连接配置覆盖 PQC；厂商公开披露，不是所有部署的独立验证。
- [Google Cloud · 2026-08-11](https://cloud.google.com/blog/products/identity-security/pqc-in-plaintext-google-clouds-post-quantum-cryptography-roadmap)：Google Cloud 更新 2029 年 PQC 就绪目标；官方披露公开 API 端点已实施混合 ML-KEM，应用与代理负载均衡可选择开启 TLS 1.3 X25519MLKEM768。路线图目标不等于已完成迁移。
- [Ericsson / Telefónica Germany · 2026-11-17](https://www.ericsson.com/en/press-releases/3/2026/ericsson-and-telefonica-germany-achieve-interoperable-quantum-safe-5g-roaming)：2026-12-21 公告披露 11-17 的德国实验室 5G 漫游 SEPP PoC，在 N32 接口实现混合后量子 TLS 并验证与传统加密互通。非北美对照；非现网商用。

## 父节点

- [通信与连接安全](sec-connectivity.md)

## 关联节点

- [Ericsson 与 Telefónica Germany 完成量子安全 5G 漫游 PoC：SEPP 混合后量子 TLS 与传统加密互通](e-01b1c0fbc69f68fb5e90d0d5.md)
- [无线网络架构](w-arch.md)
