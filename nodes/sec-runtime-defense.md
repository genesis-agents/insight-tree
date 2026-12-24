---
id: "sec-runtime-defense"
parent: "sec-ai-native"
kind: "branch"
title: "智能攻击面与运行时主动防护"
status: "结构"
tags: ["Agent security", "Runtime security", "DPU", "Autonomous WAF", "Continuous access evaluation"]
related: ["e-08c72842037ffdc6ddd2e117", "e-f8a23a4c24b2069a2e5bdda8", "n-intel"]
source_key: ""
source_url: ""
source_type: ""
event_date: ""
checked_date: "2026-12-24"
updated_at: "2026-12-24"
summary: "研究运行时独立安全域、持续身份/风险控制、跨请求攻击面检测以及从告警到经过验证的主动防御闭环。"
entities: []
---

# 智能攻击面与运行时主动防护

## 节点定义 / 研究内容

研究运行时独立安全域、持续身份/风险控制、跨请求攻击面检测以及从告警到经过验证的主动防御闭环。

## 结构演进判断（分类依据，非已证实趋势）

来自 Palo Alto Networks、Microsoft、Cloudflare 的公开技术事实体现了相互独立且互补的运行时防护、身份控制和攻击检测机制，可跟踪检测、授权、策略验证的可量化演进。

## 研究范围与边界

不把 WAF 闭测与自动阻断商用混为一谈；不将 DPU 正式可用等同于计划中的 Agent 身份集成；不替代一般算力、网络调度。

## 可验证研究问题

- 独立安全域如何在宿主受损条件下验证数据路径与安全控制隔离？
- 连续访问重评估与跨请求检测能否以可验证方式减少暴露时间和误报，并约束性能成本？

## 结构原始证据（来源直接支持的事实）

- [Palo Alto Networks · 2026-10-21](https://www.paloaltonetworks.com/blog/2026/10/advancing-agentic-ai-security-with-palo-alto-networks-and-nvidia/)：官方披露 NVIDIA BlueField DPU 上 AI Runtime Security 已正式可用，以专用基础设施信任域独立于主机实施运行时安全；与 NVIDIA Sentry 集成 Agent 身份及委托授权仍在推进，非已上线功能。厂商自述。
- [Microsoft · 2026-11-02](https://techcommunity.microsoft.com/blog/microsoft-entra-blog/global-secure-access-private-access-and-internet-access-in-one-offering/4569098)：Microsoft 披露统一采购私有与互联网访问能力（并非新产品），并说明现有身份感知控制、持续访问重评估及网络层对人和 Agent 流量的数据保护；部分 TCP/UDP 云防火墙能力为公开预览。
- [Cloudflare · 2026-12-22](https://blog.cloudflare.com/autonomous-waf/)：Cloudflare 披露 Autonomous WAF 闭测，按流量时间序列识别跨请求状态型攻击与智能体扫描，发出告警并推荐防护规则；默认不主动阻断，自动执行为计划。

## 父节点

- [AI 原生与应用网络安全](sec-ai-native.md)

## 关联节点

- [Cloudflare 发布 Autonomous WAF：跨请求状态检测智能体攻击](e-08c72842037ffdc6ddd2e117.md)
- [Cloudflare 用 eBPF 为 Realtime 构建 UDP 洪泛防护：边缘 socket 层过滤 STUN/TURN](e-f8a23a4c24b2069a2e5bdda8.md)
- [网络原生智能与设备软件](n-intel.md)
