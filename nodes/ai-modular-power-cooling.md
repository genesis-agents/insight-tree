---
id: "ai-modular-power-cooling"
parent: "ai-facility-energy"
kind: "branch"
title: "模块化供电与液冷"
status: "结构"
tags: ["Liquid cooling", "Modular data center", "Power delivery", "CDU"]
related: ["n-fabric"]
source_key: ""
source_url: ""
source_type: ""
event_date: ""
checked_date: "2026-12-22"
updated_at: "2026-12-22"
summary: "研究工厂预制的配电与液冷单元、冷板与冷却液分配、设施管路、供电和冷却联动监控，以及按需增加 IT 容量的工程方式。"
entities: []
---

# 模块化供电与液冷

## 节点定义 / 研究内容

研究工厂预制的配电与液冷单元、冷板与冷却液分配、设施管路、供电和冷却联动监控，以及按需增加 IT 容量的工程方式。

## 结构演进判断（分类依据，非已证实趋势）

既有 n-scaleout/n-fabric 的模块化网络拓扑不涉及配送电能和移除热量；o-cpo 的功耗问题位于光链路/器件层。Digi Power X 12月18日披露现有电力场址与模块化液冷拟部署，Siemens 12月1日公布模块化供电和冷却联动蓝图，Meta 10月运营方描述多代液冷设施；是独立供配电与热管理的收敛研究问题，而非单一公司新闻。

## 研究范围与边界

合同 1.6 MW 是拟部署 IT 负载；100 MW 为参考设计口径；两者不是可直接比较的运行实测容量。通信拓扑保持在原节点，不新增互联重复分支。

## 可验证研究问题

- 模块化冷却液分配与冗余电力单元能否缩短端到端部署时间，同时保持泄漏检测、热稳定性与可维护性？
- 高功率机架不同负载曲线下，液冷与配电的容量利用率、PUE、WUE 和故障隔离需怎样量化？

## 结构原始证据（来源直接支持的事实）

- [Digi Power X · 2026-12-18](https://www.digipowerx.com/press-releases/digi-power-x-announces-1716-million-five-year-ai-compute-contract-with-a-leading-ai-compute-platform-idakc787hjwbm6zdxg549ypj)：公司宣布签订五年推理算力合同，拟采用 ARMS VR 工厂预制液冷模块、现有电力场址和 Vera Rubin NVL72，IT 负载 1.6 MW，目标 2027 年 6 月开始服务；并非已经投产。
- [Siemens · 2026-12-01](https://press.siemens.com/global/en/pressrelease/siemens-nvidia-stulz-develop-holistic-100mw-blueprint-scale-ai-data-centers)：Siemens 公布面向 IEC 市场的 100 MW AI 数据中心参考蓝图，集成模块化配电、空气与液体冷却、监测和安全控制，使用工厂测试电力单元。蓝图为设计方案，不等于已经部署 100 MW 生产设施。
- [Meta Engineering · 2026-10-19](https://engineering.fb.com/2026/10/19/data-center-engineering/inside-prometheus-meta-gigawatt-scale-supercluster/)：Meta 工程博客描述 Prometheus 高功率 GPU 集群使用模块化风助液冷与设施级液冷，结合机架备电、电容托盘、设施储能及功率上限控制；属于运营方工程披露，不代表所有场址的通用效率。
- [Nautilus Data Technologies · 2026-12-17](https://nautilusdt.com/nautilus-data-technologies-sells-its-stockton-data-center/)：Nautilus 宣布出售装有其 EcoCore 冷却设备的 Stockton 数据中心，报道该设施此前由其运营，并将重心转向液冷技术商业化；不据此推算节能比例或未来部署规模。

## 父节点

- [算力设施与能源热管理](ai-facility-energy.md)

## 关联节点

- [AI 集群网络与互联](n-fabric.md)
