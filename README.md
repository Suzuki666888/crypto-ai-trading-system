# 🚀 AI 驱动加密货币量化交易系统

[English](#english) | **简体中文**

**AI-Powered Cryptocurrency Quantitative Trading System** — 集成多交易所数据、技术分析与机器学习的一站式量化交易平台，支持回测、模拟交易与实盘基础设施。

---

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/Streamlit-1.50+-red?logo=streamlit" alt="Streamlit"/>
  <img src="https://img.shields.io/badge/VectorBT-回测-green" alt="VectorBT"/>
  <img src="https://img.shields.io/badge/CCXT-多交易所-orange" alt="CCXT"/>
  <img src="https://img.shields.io/badge/LightGBM%20%7C%20XGBoost-ML-yellow" alt="ML"/>
</p>

---

## 📖 目录

- [项目简介](#-项目简介)
- [核心功能](#-核心功能)
- [系统架构](#-系统架构)
- [快速开始](#-快速开始)
- [使用指南](#-使用指南)
- [策略说明](#-策略说明)
- [数据与基础设施](#-数据与基础设施)
- [技术栈](#-技术栈)
- [路线图](#-路线图)
- [风险与免责声明](#-风险与免责声明)
- [贡献指南](#-贡献指南)
- [许可证](#-许可证)

---

## 📌 项目简介

本项目是一套**面向研究与教育的加密货币量化交易系统**，从数据获取、特征工程、策略回测、风险管理到模拟/实盘执行形成完整闭环。采用 **Streamlit** 作为统一控制台，内置 **VectorBT** 高性能回测、多种技术指标与策略、**LightGBM/XGBoost** 机器学习信号、链上数据整合，以及企业级数据湖与监控设计，适合量化爱好者学习与二次开发。

### 一句话概括

> 多交易所数据 + 技术指标 + 三类策略 + VectorBT 回测 + 风险管理 + 纸面/实盘框架 + 链上 + ML，全部在一个 Streamlit 应用里完成。

### 适用场景

- 📊 **学习量化**：理解回测流程、指标计算、策略逻辑与风险管理
- 🧪 **策略验证**：Walk-Forward、Monte Carlo、多策略对比
- 💼 **模拟交易**：无真实资金风险的订单与组合跟踪
- 🔬 **研究与扩展**：在现有模块上接入自有策略、数据源或执行逻辑

---

## 🎯 核心功能

### 1. 数据层 (Data Layer)

| 能力 | 说明 |
|------|------|
| **多交易所** | Binance、OKX、Bybit，通过 **CCXT** 统一接口；同时支持 **yfinance** 免 API 拉取 |
| **数据类型** | 历史 OHLCV K 线、可配置周期（1m/5m/15m/1h/4h/1d） |
| **批量获取** | 多交易对并行拉取，自动附加技术指标 |
| **数据湖** | Raw → Clean → Feature → Snapshots 四层架构，分区存储（按交易所/品种/周期/日期） |

### 2. 特征工程 (Feature Engineering)

- **趋势**：SMA、EMA、双均线交叉
- **动量**：RSI、MACD
- **波动**：Bollinger Bands、ATR
- **成交量**：OBV、Volume Ratio
- **价格**：收益率、对数收益、价格变化

所有特征在拉取数据时可一键附加，供策略与 ML 使用。

### 3. 交易策略 (Trading Strategies)

| 策略 | 逻辑概要 | 主要参数 |
|------|----------|----------|
| **Volume Breakout** | 放量 + 均线方向 + RSI 过滤 | 成交量阈值、均线周期 |
| **Mean Reversion** | 布林带极值 + RSI 超买超卖 | 布林周期、标准差倍数 |
| **Trend Following** | 快慢均线金叉/死叉 | 快线周期、慢线周期 |

每种策略提供 **Aggressive / Conservative** 预设（见 `strategy_presets/`），并支持在 UI 中调参。

### 4. 回测引擎 (Backtesting)

- **VectorBT** 向量化回测，支持手续费与滑点
- **Walk-Forward**：滚动训练/测试，降低过拟合
- **Monte Carlo**：收益路径模拟，评估尾部风险
- **指标**：总收益、夏普比率、最大回撤、胜率、盈亏比、交易次数等
- **多策略对比**：同一标的、同一资金下并排比较

### 5. 风险管理 (Risk Management)

- **仓位**：Kelly 准则、固定比例、单笔风险百分比
- **止损/止盈**：按比例或点数
- **约束**：最大仓位比例、最大回撤、杠杆上限

### 6. 模拟交易 (Paper Trading)

- 模拟下单、持仓与资金曲线
- 历史成交与当前持仓查看
- 支持重置账户反复演练

### 7. 进阶模块 (Advanced)

- **On-Chain**：Glassnode / Blockchain.com / CoinGecko 等链上与市场数据，与价格合并特征
- **ML 模型**：LightGBM / XGBoost 分类预测涨跌，特征重要性、信号标注
- **多策略组合**：多策略加权/投票组合回测
- **实盘框架**：OMS、TWAP/VWAP、冰山单等智能下单接口（需自行接交易所与风控）
- **监控与告警**：Prometheus 指标、价格/成交量异常检测、Telegram 通知

---

## 🏗️ 系统架构

```
MVPTracker/
├── app.py                      # Streamlit 主入口与所有页面
├── main.py                     # 可选 CLI/入口
├── pyproject.toml / uv.lock    # 依赖与锁文件
├── modules/                    # 核心业务模块
│   ├── api_config.py           # 交易所/Telegram API 配置管理
│   ├── data_fetcher.py         # 多交易所 + yfinance 数据拉取
│   ├── features.py             # 技术指标与特征工程
│   ├── strategies.py           # 三大策略实现
│   ├── strategy_presets.py     # 预设加载与默认配置
│   ├── backtesting.py          # VectorBT 回测与 Walk-Forward / Monte Carlo
│   ├── risk_management.py      # 风控与仓位计算
│   ├── paper_trading.py        # 模拟交易引擎
│   ├── portfolio.py            # 多策略组合
│   ├── ml_models.py            # LightGBM/XGBoost 训练与推理
│   ├── onchain_data.py         # 链上数据获取与特征
│   ├── live_trading.py         # 实盘 OMS / 智能路由
│   ├── monitoring.py           # 指标与异常检测、Telegram
│   ├── price_alerts.py         # 价格提醒
│   └── __init__.py
├── strategy_presets/           # 策略预设 JSON
│   ├── aggressive_mean_reversion.json
│   ├── aggressive_trend_following.json
│   ├── aggressive_volume_breakout.json
│   ├── conservative_* .json
│   └── ...
├── data_infrastructure/        # 数据湖与管道
│   ├── data_lake/
│   │   ├── raw/                # 原始数据（按交易所/品种/日期分区）
│   │   ├── clean/              # 清洗与标准化
│   │   ├── feature/            # 特征层
│   │   └── snapshots/           # 时点快照
│   ├── scripts/
│   │   ├── init_data_lake.py
│   │   └── create_partitioned_structure.py
│   └── docs/                   # 架构、Schema、运维文档
├── styles/
│   └── custom.css              # Streamlit 自定义样式
├── CONTRIBUTING.md             # 贡献与开发规范
└── README.md                   # 本文件
```

**数据流概览**：  
交易所/链上 → Raw → Clean → Feature → 回测 / ML / 实盘信号 → 风控 → 模拟或实盘执行。

---

## 🚀 快速开始

### 环境要求

- **Python** 3.11+
- 推荐使用 **uv** 或 **pip** 安装依赖

### 安装与运行

```bash
# 克隆仓库（请将仓库名替换为你实际的 GitHub 仓库名）
git clone https://github.com/your-username/ai-crypto-quant-platform.git
cd ai-crypto-quant-platform

# 使用 uv（推荐）
uv sync

# 或使用 pip
pip install -e .

# 启动 Streamlit 应用
streamlit run app.py
```

浏览器访问默认地址（如 `http://localhost:8501`）即可进入控制台。

### 最小可用流程（无需 API Key）

1. 打开 **Data Fetching**，选择交易所与交易对，使用 yfinance 拉取历史 K 线（无需配置交易所 API）。
2. 在 **Backtesting** 选择已拉取的数据，选择策略并设置资金与手续费，点击 **Run Backtest**。
3. 在 **Strategy Analysis** 中可做 Walk-Forward 与 Monte Carlo。
4. 在 **Paper Trading** 中做模拟买卖。

如需交易所实时数据或实盘，请在 **Home** 的 API 配置中填写对应环境的 API Key（建议先用测试网）。

---

## 📊 使用指南

### 数据获取

- **单品种**：选择交易所、交易对、周期、历史天数 → Fetch Data。  
- **批量**：在 Batch 标签下输入多行交易对，一次拉取多个品种。  
- 数据会缓存在 session 中，并自动附加技术指标；可导出或接数据湖脚本落盘。

### 回测

- 选择已缓存的数据 → 选择策略（Volume Breakout / Mean Reversion / Trend Following）并调整参数。  
- 设置初始资金、手续费、滑点 → Run Backtest。  
- 查看收益曲线、回撤、交易列表与指标；支持导出 CSV。  
- **Strategy Comparison** 可对同一标的跑三种策略并对比收益与曲线。

### 策略分析

- **Walk-Forward**：设置训练/测试长度，滚动验证策略稳定性。  
- **Monte Carlo**：基于历史收益分布做路径模拟，查看分位数与风险。

### 模拟交易

- 在 Paper Trading 页按当前缓存价格下单，查看持仓与资金曲线。  
- 支持市价单式快速买卖与重置账户。

### 风险管理

- 配置最大仓位、最大回撤、止损/止盈比例、单笔风险等。  
- 使用 Kelly 计算器根据胜率与盈亏比给出理论仓位建议（实际建议使用半 Kelly 或更保守）。

### 链上数据

- 选择资产与历史区间，拉取交易所净流入、巨鲸交易、活跃地址等（视配置为 Glassnode 或免费源）。  
- 可与已拉取的 K 线合并，生成带链上特征的 DataFrame 供回测或 ML 使用。

### ML 模型

- 选择已缓存数据与目标周期（预测未来 N 根 K 线涨跌）。  
- 训练 LightGBM 或 XGBoost，查看准确率、F1、特征重要性。  
- 使用训练好的模型生成多空信号，并在图表上标注。

### 多策略组合

- 在 Portfolio 页添加多个策略及权重。  
- 选择组合方式（加权/多数投票/一致同意）并回测组合表现。

### 实盘与监控

- **Live Trading**：配置交易所与模式（测试网/实盘），使用 TWAP/VWAP、冰山单等（需自行接真实 API 与风控）。  
- **Monitoring**：查看模拟指标、异常检测结果，配置 Telegram 测试告警。

---

## 📈 策略说明

### Volume Breakout（成交量突破）

- **做多**：成交量显著放大 + 价格在均线之上 + RSI 非超买。  
- **做空**：成交量放大 + 价格在均线之下 + RSI 非超卖。  
- 参数：成交量阈值倍数、均线周期。

### Mean Reversion（均值回归）

- **做多**：价格触及下轨 + RSI 超卖。  
- **做空**：价格触及上轨 + RSI 超买。  
- 参数：布林周期、标准差倍数。

### Trend Following（趋势跟踪）

- **做多**：快线上穿慢线。  
- **做空**：快线下穿慢线。  
- 参数：快线周期、慢线周期。

预设文件位于 `strategy_presets/`，可在应用内通过预设管理器加载或修改。

---

## 📁 数据与基础设施

### 数据湖 (Data Lake)

- **Raw**：按交易所（如 Binance/OKX/Bybit）、数据类型（kline/orderbook/trades）、周期与日期分区存储原始数据。  
- **Clean**：去重、校验、时区与符号标准化。  
- **Feature**：衍生特征与 ML 所需特征表。  
- **Snapshots**：时点快照，便于复现实验。

脚本：`data_infrastructure/scripts/init_data_lake.py`、`create_partitioned_structure.py`。  
详细设计见 `data_infrastructure/docs/DATA_LAKE_ARCHITECTURE.md` 等。

### 分区与存储

- K 线按 `exchange/symbol/timeframe/YYYY/MM/DD` 或类似分区。  
- 支持 Parquet 与后续时序库（如 ClickHouse/TimescaleDB）的扩展设计。

---

## 🛠️ 技术栈

| 类别 | 技术 |
|------|------|
| 语言与运行时 | Python 3.11+ |
| 前端/控制台 | Streamlit |
| 数据与计算 | Pandas, NumPy |
| 交易所接口 | CCXT, yfinance |
| 技术指标 | ta |
| 回测 | VectorBT |
| 机器学习 | LightGBM, XGBoost, scikit-learn |
| 可视化 | Plotly |
| 监控与告警 | prometheus-client, Telegram Bot |
| 依赖与包管理 | uv / pyproject.toml |

---

## 🗺️ 路线图

- **数据与管道**：完善 Raw → Clean → Feature 管道与时序库集成。  
- **策略与组合**：更多策略、组合优化与风险聚合。  
- **ML**：特征重要性（如 SHAP）、时序/强化学习探索。  
- **链上**：更多链上指标与情绪指标。  
- **实盘**：WebSocket 实时数据、生产级监控与告警、回放与审计。

---

## ⚠️ 风险与免责声明

**仅供教育与研究使用。**

- 加密货币交易具有高风险，可能导致本金损失。  
- 本系统按“原样”提供，不构成投资建议。  
- 使用实盘前请务必：充分回测、Walk-Forward 验证、模拟盘测试、小资金试运行并遵守当地法规。  
- 开发者不对使用本系统造成的任何财务损失负责。  
- **安全**：勿将 API Key 提交到仓库；使用环境变量或安全存储（如 Replit Secrets）；建议测试网与权限最小化。

---

## 🤝 贡献指南

欢迎提交 Issue、文档改进和 Pull Request。请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)，并遵循其中的代码风格、提交信息与分支规范。

---

## 📄 许可证

本项目以教育为目的提供；具体许可以仓库内 LICENSE 文件为准。

---

<a name="english"></a>

## English (Summary)

**AI-Powered Cryptocurrency Quantitative Trading System** — A full-stack platform for backtesting, paper trading, and live trading infrastructure. Features multi-exchange data (Binance, OKX, Bybit) via CCXT/yfinance, technical indicators, three built-in strategies (Volume Breakout, Mean Reversion, Trend Following), VectorBT backtesting with walk-forward and Monte Carlo, risk management, on-chain data, LightGBM/XGBoost ML signals, multi-strategy portfolio, and a Streamlit UI. Includes an enterprise-style data lake (raw/clean/feature/snapshots) and monitoring/alerting. For educational and research use only; no investment advice or liability.

---

**推荐 GitHub 仓库名：** `ai-crypto-quant-platform` 或 `crypto-ai-trading-system`
