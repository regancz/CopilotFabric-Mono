# CopilotFabric

A Fabric-based auto-tuning system that automatically provides parameter
configurations for optimal performance.

给 Hyperledger Fabric 网络自动推荐参数配置的调优系统：以 Caliper 压测为反馈，
用 SPSA / MO-ASPSA(NSGA2) / MOPSO 等算法搜索参数空间，并训练性能预测模型
（传统 ML + BP 神经网络）加速评估。本仓库是系统的唯一主页。

## Architecture

```mermaid
graph LR
  Web["web<br/>Vue 控制台"] -->|REST| API["server<br/>Flask API / 优化 / 预测"]
  Java["java-server<br/>XXL-JOB / Nacos / Mongo"] -->|POST /api/optimize/model/*| API
  API --> Deploy["Benchmark_Deploy_Tool<br/>SSH 编排"]
  Deploy --> Fabric["Fabric 测试网 + Caliper + 监控栈"]
  Deploy -.压测指标.-> API
```

| 流程 | 入口 | 说明 |
|---|---|---|
| 部署 | `server/Benchmark_Deploy_Tool/`（`python -m Benchmark_Deploy_Tool.main --dry-run`） | SSH 编排 Fabric 测试网与 Caliper 压测 |
| 调优 | `server/.../service/optimize.py` | SPSA / MO-ASPSA / MOPSO 参数搜索 |
| 预测 | `server/.../service/prediction_model.py` | Lasso 特征选择 + 传统模型 / BPNN 训练 |
| 监控 | `web/` + `server/.../api/dashboard.py` | 节点/交易计数、Grafana / Nacos / MinIO 面板 |

## Quickstart —— 不起 Fabric 的轻量验证

轻量（mock）模式不需要 Fabric / MySQL / MinIO / Nacos，几分钟即可验证全部流程：

```bash
cd server
python3.10 -m venv .venv && . .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cpu  # CPU 轮子
pip install -r requirements.txt

python -m pytest -q                                  # 四条流程的自动化验证
python -m Benchmark_Deploy_Tool.main --dry-run        # 部署编排的配置校验与命令预览
```

轻量模式由 `COPILOTFABRIC_RUN__MODE=mock`（或配置 `Run.Mode: mock`）切换：服务层的调优
循环（`aspsa_maximize` / `moaspsa_minimize` / `mopso_maximize`）在合成响应面上完整执行；
HTTP 接口在 mock 下返回样例响应（真实部署/训练调用只在 real 模式触发），均不触碰外部服务。

真实部署（自建 Fabric 实验室）：把 `server/Benchmark_Deploy_Tool/config.example.yaml`
复制为 `config.yaml` 并填入真实值（`config.yaml` 已被 git 忽略），
详见 [server/Benchmark_Deploy_Tool/](server/Benchmark_Deploy_Tool/) 与
[server/Benchmark_Deploy_Tool_Remote/](server/Benchmark_Deploy_Tool_Remote/)。
训练产物按 `Models.Dir`（默认 `./models/`）组织：`model_dict/` 存放 BPNN 与传统模型
（`model_dict/<model>/<name>_<payload>_<target>.*`），`traditional_model/` 存放代理模型。
Fabric 连接所需的证书与私钥请自备，本仓库不含任何密钥材料。

各组件细节：[server/](server/) · [java-server/](java-server/) · [web/](web/)。
三条流水线（server-ci / java-ci / web-ci）均不依赖 Docker 或外部服务。

## License

MIT，见 [LICENSE](LICENSE)。`web/` 基于 vue-admin-template（MIT），
上游版权声明见 [web/README.md](web/README.md)。
