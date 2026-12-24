---
id: "sec-ai-native"
parent: "security"
kind: "domain"
title: "AI 原生与应用网络安全"
status: "结构"
tags: ["AI security", "Agent security", "DPU", "WAF", "Zero Trust"]
related: ["e-08c72842037ffdc6ddd2e117", "e-f8a23a4c24b2069a2e5bdda8", "n-intel", "ai-infrastructure"]
source_key: ""
source_url: ""
source_type: ""
event_date: ""
checked_date: "2026-12-24"
updated_at: "2026-12-24"
summary: "研究对 AI Agent、云应用及网络交互的持续身份与权限控制、独立运行时安全、流量行为检测和安全自治。"
entities: []
---

# AI 原生与应用网络安全

## 节点定义 / 研究内容

研究对 AI Agent、云应用及网络交互的持续身份与权限控制、独立运行时安全、流量行为检测和安全自治。

## 结构演进判断（分类依据，非已证实趋势）

DPU 独立安全域、身份感知网络控制与跨请求 WAF 检测来自三个机构独立披露，支撑从应用连接到实际执行权限与行为的长期研究。

## 研究范围与边界

区别于连接协议密码演进，也不重复计算芯片性能、网络控制面优化或一般业务数据治理；必须区分试验、正式发布及未来计划。

## 可验证研究问题

- 如何识别跨请求、跨身份攻击而保障正常应用流量，验证检测指标与响应时延？
- 如何在独立信任域约束 Agent 访问、权限委托与运行时行为，验证端到端审计？

## 结构原始证据（来源直接支持的事实）

- [Palo Alto Networks · 2026-10-21](https://www.paloaltonetworks.com/blog/2026/10/advancing-agentic-ai-security-with-palo-alto-networks-and-nvidia/)：官方披露 NVIDIA BlueField DPU 上 AI Runtime Security 已正式可用，以专用基础设施信任域独立于主机实施运行时安全；与 NVIDIA Sentry 集成 Agent 身份及委托授权仍在推进，非已上线功能。厂商自述。
- [Microsoft · 2026-11-02](https://techcommunity.microsoft.com/blog/microsoft-entra-blog/global-secure-access-private-access-and-internet-access-in-one-offering/4569098)：Microsoft 披露统一采购私有与互联网访问能力（并非新产品），并说明现有身份感知控制、持续访问重评估及网络层对人和 Agent 流量的数据保护；部分 TCP/UDP 云防火墙能力为公开预览。
- [Cloudflare · 2026-12-22](https://blog.cloudflare.com/autonomous-waf/)：Cloudflare 披露 Autonomous WAF 闭测，按流量时间序列识别跨请求状态型攻击与智能体扫描，发出告警并推荐防护规则；默认不主动阻断，自动执行为计划。

## 父节点

- [网络安全](security.md)

## 关联节点

- [Cloudflare 发布 Autonomous WAF：跨请求状态检测智能体攻击](e-08c72842037ffdc6ddd2e117.md)
- [Cloudflare 用 eBPF 为 Realtime 构建 UDP 洪泛防护：边缘 socket 层过滤 STUN/TURN](e-f8a23a4c24b2069a2e5bdda8.md)
- [网络原生智能与设备软件](n-intel.md)
- [AI 算力基础设施](ai-infrastructure.md)
