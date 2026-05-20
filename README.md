# 宏观监测系统

本地宏观数据监测网页系统，参考热力图风格呈现 26 个国内+海外宏观指标，并提供与 12 个市场标的（股指/债券收益率/资金利率）的关系分析。

## 项目结构

- `data/` — Python ETL 脚本，从 iChoice 拉取数据
- `config/indicators.yaml` — 指标元数据
- `frontend/` — Vite + React 前端
- `update.sh` — 一键数据更新

## 首次使用

```bash
# Python 依赖
pip install -r requirements.txt

# 前端依赖
cd frontend && npm install
```

## 日常使用

```bash
# 1. 更新数据
./update.sh

# 2. 启动前端
cd frontend && npm run dev -- --host

# 3. 浏览器访问 http://localhost:5173
#    局域网访问 http://<IPv4>:5173
```

## 数据源

- iChoice EMQuantAPI（东方财富 Choice 量化接口）
- 账号配置在 `data/fetch_*.py` 内

## 数据更新频率

- 国内宏观月度数据通常在每月 10-20 日发布
- GDP 季度数据在季度末后约 20 天发布
- 海外数据（美国 CPI、非农、PMI）一般月初/月中发布
- **建议**：每月 20 日运行一次 `./update.sh`

## 已知限制 / 后续改进

- DR007 / LPR_1Y 暂未找到稳定 iChoice 代码，已在 `config/indicators.yaml` 注释；待手动修复后取消注释即可
- DualAxisChart 早期月份若市场标的尚无数据，会断线（如 Y10 从 2015-05 开始，与从 2015-01 开始的 CPI 不完全对齐）
- iChoice 账号同时只允许一个登录会话，运行 ETL 时确保桌面 iChoice 客户端已退出
- 前端目前为桌面端布局，未做移动端适配
- 海外指标已配置但实际拉取需 iChoice 海外数据权限，无权限时会 SKIP

## 项目文档

- 设计文档: [docs/2026-05-14-design.md](docs/2026-05-14-design.md)
- 实施计划: [docs/2026-05-14-implementation-plan.md](docs/2026-05-14-implementation-plan.md)
