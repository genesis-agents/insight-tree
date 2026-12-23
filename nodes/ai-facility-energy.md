---
id: "ai-facility-energy"
parent: "ai-infrastructure"
kind: "domain"
title: "算力设施与能源热管理"
status: "结构"
tags: ["AI data center", "Power delivery", "Thermal management", "Liquid cooling"]
related: ["n-fabric", "w-energy"]
source_key: ""
source_url: ""
source_type: ""
event_date: ""
checked_date: "2026-12-22"
updated_at: "2026-12-22"
summary: "研究 AI 算力从电网与场址到机架的供配电、瞬态功率、散热、制冷、能源管理、安全可靠性与容量部署。"
entities: []
---

# 算力设施与能源热管理

## 节点定义 / 研究内容

研究 AI 算力从电网与场址到机架的供配电、瞬态功率、散热、制冷、能源管理、安全可靠性与容量部署。

## 结构演进判断（分类依据，非已证实趋势）

w-energy 是无线设备节能；o-transport 是光传输系统；n-fabric 是集群数据网络，均不研究兆瓦级算力设施的供配电及热交换。Meta 10月设施运营披露和本周 Digi Power X 模块化拟部署、Nautilus 液冷技术商业化披露形成不同厂商的持续证据。

## 研究范围与边界

不重复通信设备低功耗、光模块功耗和网络调度研究；设备/链路能效只作设施负载输入。企业设计、合同及运营方披露不等同独立复现实验或实际全部投产。

## 可验证研究问题

- 机架功率瞬态与冷却动态怎样耦合，影响设施可用算力和可靠性？
- 基于实际 IT 负载、PUE/WUE、冗余和折损，怎样比较不同电力与热管理方案？

## 结构原始证据（来源直接支持的事实）

- [Digi Power X · 2026-12-18](https://www.digipowerx.com/press-releases/digi-power-x-announces-1716-million-five-year-ai-compute-contract-with-a-leading-ai-compute-platform-idakc787hjwbm6zdxg549ypj)：公司宣布签订五年推理算力合同，拟采用 ARMS VR 工厂预制液冷模块、现有电力场址和 Vera Rubin NVL72，IT 负载 1.6 MW，目标 2027 年 6 月开始服务；并非已经投产。
- [Meta Engineering · 2026-10-19](https://engineering.fb.com/2026/10/19/data-center-engineering/inside-prometheus-meta-gigawatt-scale-supercluster/)：Meta 工程博客描述 Prometheus 高功率 GPU 集群使用模块化风助液冷与设施级液冷，结合机架备电、电容托盘、设施储能及功率上限控制；属于运营方工程披露，不代表所有场址的通用效率。
- [Siemens · 2026-12-01](https://press.siemens.com/global/en/pressrelease/siemens-nvidia-stulz-develop-holistic-100mw-blueprint-scale-ai-data-centers)：Siemens 公布面向 IEC 市场的 100 MW AI 数据中心参考蓝图，集成模块化配电、空气与液体冷却、监测和安全控制，使用工厂测试电力单元。蓝图为设计方案，不等于已经部署 100 MW 生产设施。
- [Nautilus Data Technologies · 2026-12-17](https://nautilusdt.com/nautilus-data-technologies-sells-its-stockton-data-center/)：Nautilus 宣布出售装有其 EcoCore 冷却设备的 Stockton 数据中心，报道该设施此前由其运营，并将重心转向液冷技术商业化；不据此推算节能比例或未来部署规模。

## 父节点

- [AI 算力基础设施](ai-infrastructure.md)

## 关联节点

- [AI 集群网络与互联](n-fabric.md)
- [无线能效与设备智能](w-energy.md)
