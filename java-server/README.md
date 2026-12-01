# CopilotFabric Java Server

CopilotFabric 系统的任务调度与配置发布层（Spring Boot 2.7，Java 11/17）。

**职责**

- XXL-JOB 定时任务：触发 Python 优化 API（`/api/optimize/model/...` 的
  fabricBenchmark、bpnnPrediction、baselinePrediction、aspsaOptimize、
  moaspsaOptimize、mopsoOptimize）
- 把调优产出的参数配置发布到 Nacos（dataId `test.hyperledger.fabric.config`，
  group `optimize:<algo>`）
- Mongo 存储运行日志（LogEntry / LogVo）

## 模块

| 模块 | 内容 |
|---|---|
| `copilotfabric-api` | Spring Boot 应用：XXL-JOB handlers、REST 控制器、Nacos/调度配置 |
| `copilotfabric-dao` | Mongo 实体与仓库（LogEntry、LogVo） |
| `copilotfabric-common` / `copilotfabric-remote` / `copilotfabric-task` | 预留模块（暂空） |

## 配置（application.properties）

| 键 | 说明 |
|---|---|
| `copilotfabric.optimize-api-base-url` | Python optimize API 基地址 |
| `copilotfabric.nacos.server-addr` | Nacos 配置中心地址 |
| `copilotfabric.nacos.namespace` | Nacos namespace |
| `xxl.job.admin.addresses` | XXL-JOB 调度中心地址 |

## 测试

```bash
mvn -pl copilotfabric-api -am test
```

单测为纯 Mockito（RestTemplate / Nacos ConfigService 均为 mock），
不需要任何外部服务。

## Fabric 连接（可选，未完工）

`FabricConnectionService` / `FabricConfiguration` 相关代码为未完工脚手架
（默认禁用）。如需启用，须自备 Fabric 网络的 connection.json、证书与私钥；
**本仓库不包含任何密钥材料**。
