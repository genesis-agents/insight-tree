---
id: "security"
parent: "root"
kind: "theme"
title: "网络安全"
status: "结构"
tags: ["Cybersecurity", "PQC", "Zero Trust", "AI security"]
related: ["e-01b1c0fbc69f68fb5e90d0d5", "e-08c72842037ffdc6ddd2e117", "e-f8a23a4c24b2069a2e5bdda8", "communication", "ai-infrastructure"]
source_key: ""
source_url: ""
source_type: ""
event_date: ""
checked_date: "2026-12-24"
updated_at: "2026-12-24"
summary: "以可信连接、可验证的身份权限、密码与运行时隔离、网络攻击面防护及安全自治为核心的长期研究主题，覆盖通信、云和 AI 基础设施的交叉安全。"
entities: []
---

# 网络安全

## 节点定义 / 研究内容

以可信连接、可验证的身份权限、密码与运行时隔离、网络攻击面防护及安全自治为核心的长期研究主题，覆盖通信、云和 AI 基础设施的交叉安全。

## 结构演进判断（分类依据，非已证实趋势）

现有通信研究把安全证据分别归在无线架构与网络自治等节点，缺少以威胁、信任和安全策略有效性为统一研究对象的独立分类。密码迁移和运行时防护的多个独立原始事件表明两个可持续跟踪的不同领域。

## 研究范围与边界

不重复无线、光和网络通信的吞吐、物理传输、状态分发及算力供给研究；旧证据仅跨域关联。业务风险、漏洞披露、厂商能力和可复现实验分开，不将安全技术发布直接视为有效性结论。

## 可验证研究问题

- 后量子迁移与访问控制如何在跨域连接中量化互操作、开销及风险？
- AI Agent 的执行控制和网络主动防御如何同时实现可验证授权、低误报与运行时隔离？

## 结构原始证据（来源直接支持的事实）

- [Cloudflare · 2026-02-23](https://www.cloudflare.com/press/press-releases/2026/cloudflare-becomes-the-first-and-only-sase-platform-to-support-modern-post/)：Cloudflare 宣布为 IPsec WAN 及 Cloudflare One Appliance 增加后量子加密，使 SASE 涉及的主要网络连接配置覆盖 PQC；厂商公开披露，不是所有部署的独立验证。
- [Google Cloud · 2026-08-11](https://cloud.google.com/blog/products/identity-security/pqc-in-plaintext-google-clouds-post-quantum-cryptography-roadmap)：Google Cloud 更新 2029 年 PQC 就绪目标；官方披露公开 API 端点已实施混合 ML-KEM，应用与代理负载均衡可选择开启 TLS 1.3 X25519MLKEM768。路线图目标不等于已完成迁移。
- [Ericsson / Telefónica Germany · 2026-11-17](https://www.ericsson.com/en/press-releases/3/2026/ericsson-and-telefonica-germany-achieve-interoperable-quantum-safe-5g-roaming)：2026-12-21 公告披露 11-17 的德国实验室 5G 漫游 SEPP PoC，在 N32 接口实现混合后量子 TLS 并验证与传统加密互通。非北美对照；非现网商用。
- [Palo Alto Networks · 2026-10-21](https://www.paloaltonetworks.com/blog/2026/10/advancing-agentic-ai-security-with-palo-alto-networks-and-nvidia/)：官方披露 NVIDIA BlueField DPU 上 AI Runtime Security 已正式可用，以专用基础设施信任域独立于主机实施运行时安全；与 NVIDIA Sentry 集成 Agent 身份及委托授权仍在推进，非已上线功能。厂商自述。
- [Microsoft · 2026-11-02](https://techcommunity.microsoft.com/blog/microsoft-entra-blog/global-secure-access-private-access-and-internet-access-in-one-offering/4569098)：Microsoft 披露统一采购私有与互联网访问能力（并非新产品），并说明现有身份感知控制、持续访问重评估及网络层对人和 Agent 流量的数据保护；部分 TCP/UDP 云防火墙能力为公开预览。
- [Cloudflare · 2026-12-22](https://blog.cloudflare.com/autonomous-waf/)：Cloudflare 披露 Autonomous WAF 闭测，按流量时间序列识别跨请求状态型攻击与智能体扫描，发出告警并推荐防护规则；默认不主动阻断，自动执行为计划。

## 父节点

- [洞察树 Insight Tree](root.md)

## 关联节点

- [Ericsson 与 Telefónica Germany 完成量子安全 5G 漫游 PoC：SEPP 混合后量子 TLS 与传统加密互通](e-01b1c0fbc69f68fb5e90d0d5.md)
- [Cloudflare 发布 Autonomous WAF：跨请求状态检测智能体攻击](e-08c72842037ffdc6ddd2e117.md)
- [Cloudflare 用 eBPF 为 Realtime 构建 UDP 洪泛防护：边缘 socket 层过滤 STUN/TURN](e-f8a23a4c24b2069a2e5bdda8.md)
- [通信技术](communication.md)
- [AI 算力基础设施](ai-infrastructure.md)
