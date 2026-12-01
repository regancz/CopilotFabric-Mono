# CopilotFabric Web

CopilotFabric 系统的 Web 控制台（Vue 2 + Element UI）：概览 / 参数调优 / 监控。

**功能**

- 概览：Fabric 网络节点与交易计数（调用 server 的 `/api/dashboard/*`）
- 调优：发起 ASPSA / MO-ASPSA / MOPSO 调优与模型训练任务
  （调用 `/api/optimize/model/*`，定时触发由 java-server 的 XXL-JOB 负责）
- 监控：内嵌 Grafana / Nacos / MinIO / XXL-JOB 面板
  （iframe 地址在 `src/views/fabric/*/index.vue` 中配置）

## 开发

```bash
npm install
npm run dev        # http://localhost:9528
```

## 构建

```bash
npm run build:stage
npm run build:prod
```

## 测试

```bash
npm run test:ci    # eslint + jest 单测
```

Node 16+（Node 17 及以上需 `NODE_OPTIONS=--openssl-legacy-provider`，
webpack 4 的兼容要求）。

## Mock 后端

`mock/` 目录提供本地 mock 数据；后端 API 的轻量（mock）模式见根 README 的
Quickstart。

## 致谢与许可

基于 [vue-admin-template](https://github.com/PanJiaChen/vue-admin-template)
（MIT），保留其版权声明如下；其余代码以 MIT 发布，见仓库根 `LICENSE`。

```
MIT License - Copyright (c) 2017-present PanJiaChen
```
