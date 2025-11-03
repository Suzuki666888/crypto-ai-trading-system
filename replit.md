# AI-Powered Crypto Trading System

## Project Overview
An automated cryptocurrency trading system with comprehensive backtesting, risk management, and paper trading capabilities. Built with Python and Streamlit, integrating multiple exchanges via CCXT.

## Recent Changes (October 28, 2025)

### 🏗️ Enterprise Data Infrastructure (Latest - Task 16)
- **4-Layer Data Lake Architecture**: Designed and implemented production-grade data lake
  - **Raw Layer**: Immutable source data from exchanges and on-chain providers
  - **Clean Layer**: Validated, deduplicated, standardized data
  - **Feature Layer**: Engineered features optimized for ML (4 initial indicators, extensible to 20+)
  - **Snapshots Layer**: Point-in-time snapshots for reproducibility and compliance
  
- **Comprehensive Documentation**: 
  - Data lake architecture design (DATA_LAKE_ARCHITECTURE.md)
  - Layer-specific README files for each data layer
  - Feature registry YAML catalog with metadata
  - Data governance, retention policies, and SLAs
  
- **Directory Structure**: 
  - 53 base directories across 4 layers (empty, ready for data ingestion)
  - Date partitions created for last 7 days (2025-10-22 to 2025-10-28)
  - Organized by exchange, symbol, timeframe, and data type
  - Support for Binance, OKX, Bybit exchanges (directory structure ready)
  - Partitioning strategy: symbol/YYYY/MM/DD for optimal queries
  - **Note**: Directories are currently empty (populated via Tasks 28-45)
  
- **Initialization Tools**: 
  - `init_data_lake.py` script for automated setup
  - 53 base directories + 120 date-partitioned subdirectories = 173 total
  - .gitkeep files for version control (empty directories ready for data)
  - Feature registry with 4 initial feature definitions (rsi_14, macd, bb_width, orderbook_imbalance)
  - Sample snapshot manifests (metadata.json format examples)

### 🎨 UI/UX Redesign
- **赛博朋克科技风格主题**：完全重新设计的用户界面
  - 深色暗黑背景渐变（#0a0e27 → #1a1f3a）
  - 霓虹青色（#00ffff）和霓虹绿（#00ff88）作为主要强调色
  - 所有文字标题添加发光动画效果
  - 玻璃态卡片设计（backdrop-filter blur效果）
  
- **视觉增强元素**：
  - 交互式按钮：渐变背景 + 悬停发光效果 + 阴影动画
  - 自定义滚动条：青绿渐变设计
  - Tab标签：选中状态发光边框
  - 进度条：彩虹渐变动画
  - 状态指示器：带脉冲动画的圆点（在线/离线/警告）
  
- **主页全新设计**：
  - 大气欢迎横幅（4rem超大标题）
  - 4列系统状态仪表盘卡片
  - 6个核心功能展示卡片（2列布局）
  - 技术栈展示（4列网格）
  - 5步快速开始指南（编号卡片布局）
  - 风险提示警告框
  
- **所有11个页面标题优化**：
  - 居中对齐的大标题设计
  - 双语描述行（中文 + 技术关键词高亮）
  - 统一的视觉风格和间距

### 🚀 Phase 1-2 功能完成
- ✅ Phase 1 (MVP): Complete trading system with data fetching, strategies, backtesting, risk management, paper trading
- ✅ Phase 2 (Advanced): Completed all advanced features
  - On-chain data integration (Glassnode/Nansen APIs with mock fallback)
  - ML models (LightGBM/XGBoost with feature importance analysis)
  - Multi-strategy portfolio management with optimization
  - Live trading execution engine (OMS, TWAP/VWAP/Iceberg routing)
  - Real-time monitoring (Prometheus metrics, anomaly detection, Telegram alerts)
- Extended Streamlit dashboard from 6 to 11 pages (added 5 Phase 2 pages)
- ✅ MVP Optimizations (Latest):
  - **Batch Data Fetching**: Multi-symbol parallel data retrieval with progress tracking
  - **Strategy Comparison**: Side-by-side backtesting of all 3 strategies with visual comparisons
  - **Enhanced Paper Trading**: Real-time candlestick charts with entry price markers, quick trade buttons
  - **CSV Export**: Download backtest metrics, trades, and comparison reports
- ✅ Advanced Enhancements (Latest):
  - **Extended Technical Indicators**: Added 8 new indicators fully integrated into feature engineering
    - Stochastic Oscillator (K, D signals)
    - VWAP (Volume Weighted Average Price)
    - ADX (Average Directional Index with +DI/-DI)
    - Williams %R momentum indicator
    - MFI (Money Flow Index)
    - Keltner Channel (3 bands)
    - ROC (Rate of Change)
    - Ichimoku Cloud (4 components)

## Project Architecture

### Data Infrastructure Structure (Phase 3)
```
data_infrastructure/
├── data_lake/              # 4-layer data lake architecture
│   ├── raw/               # Immutable source data (30d hot, ∞ cold)
│   │   ├── exchanges/    # Binance, OKX, Bybit
│   │   ├── onchain/      # Glassnode, Nansen
│   │   └── metadata/     # Exchange info, fees
│   ├── clean/             # Validated & standardized (30d hot, 270d total)
│   │   ├── trades/       # Deduplicated tick data
│   │   ├── orderbook_snapshots/  # L2/L3 depth
│   │   ├── klines/       # OHLCV (1m/5m/15m/1h/4h/1d)
│   │   └── onchain_metrics/
│   ├── feature/           # Engineered features (30d hot, 180d total)
│   │   ├── v1/           # Feature version control
│   │   │   ├── technical_indicators/
│   │   │   ├── microstructure/
│   │   │   ├── statistical/
│   │   │   ├── time_features/
│   │   │   └── onchain/
│   │   └── feature_registry.yaml  # Feature catalog
│   └── snapshots/         # Point-in-time snapshots (∞ retention)
│       ├── training/     # ML training data snapshots
│       ├── backtesting/  # Strategy validation data
│       ├── compliance/   # Regulatory snapshots
│       └── emergency/    # Pre-deployment backups
├── schemas/               # Database schemas (ClickHouse/TimescaleDB)
├── pipelines/             # ETL/ELT pipeline code
│   ├── ingestion/        # WebSocket & REST collectors
│   ├── transformation/   # Data cleaning & features
│   ├── validation/       # Data quality checks
│   └── orchestration/    # Prefect DAGs
├── monitoring/            # Data quality & performance
└── docs/                  # Architecture documentation
```

### Modules Structure
```
modules/
├── data_fetcher.py       - Exchange integration and data retrieval
├── features.py           - Technical indicator calculations
├── strategies.py         - Trading strategy implementations
├── backtesting.py        - Vectorbt backtesting with walk-forward analysis
├── risk_management.py    - Position sizing and risk controls
├── paper_trading.py      - Simulated trading execution
├── onchain_data.py       - On-chain metrics (Glassnode/Nansen integration)
├── ml_models.py          - ML training pipeline (LightGBM/XGBoost)
├── portfolio.py          - Multi-strategy portfolio management
├── live_trading.py       - Live execution engine with smart routing
└── monitoring.py         - Prometheus metrics, alerts, anomaly detection
```

### Dashboard Pages
**Phase 1 (MVP):**
1. **Home**: System overview and quick start guide
2. **Data Fetching**: Multi-exchange data retrieval with visualization
3. **Backtesting**: Strategy backtesting with performance metrics
4. **Strategy Analysis**: Walk-forward analysis and Monte Carlo simulation
5. **Paper Trading**: Simulated live trading environment
6. **Risk Management**: Risk parameter configuration and Kelly Criterion

**Phase 2 (Advanced):**
7. **On-Chain Data**: Whale tracking, exchange flows, active addresses
8. **ML Models**: LightGBM/XGBoost training with feature importance
9. **Multi-Strategy Portfolio**: Portfolio construction and optimization
10. **Live Trading**: Order management with TWAP/VWAP routing
11. **Monitoring**: Prometheus metrics, anomaly detection, Telegram alerts

## Technology Stack
- **Language**: Python 3.11
- **Framework**: Streamlit
- **Exchange Integration**: CCXT
- **Backtesting**: VectorBT
- **Technical Analysis**: ta library
- **Visualization**: Plotly
- **Data Processing**: Pandas, NumPy
- **ML Ready**: scikit-learn

## Key Features
- Multi-exchange support (Binance, OKX, Bybit)
- 20+ technical indicators
- 3 built-in trading strategies
- Realistic backtesting with commission/slippage
- Walk-forward validation
- Monte Carlo risk simulation
- Paper trading mode with real-time charts
- Kelly Criterion position sizing
- Comprehensive risk management
- Batch data fetching for multiple symbols
- Multi-strategy comparison and visualization
- CSV export for backtest results

## Configuration
- Server runs on port 5000
- Streamlit config in `.streamlit/config.toml`
- Workflow: `streamlit run app.py --server.port 5000`

## User Preferences
- Focus on production-ready, robust implementations
- Emphasis on risk management and backtesting validation
- Realistic market simulation (commission, slippage)
- Educational and research-oriented
- Clear separation of concerns in modular architecture

## Phase 3 (Data Infrastructure - Completed)
**Current Status**: Task 16/45 completed

## Phase 4 (API Integration & Feature Enhancement - In Progress)
**Current Status**: Task api-4/23 in progress

### Completed Tasks
✅ **Task api-1**: API密钥管理系统
- 创建APIConfigManager（支持Binance/OKX/Bybit/Telegram）
- 从Replit Secrets安全加载配置
- Home页面集成API配置界面
- 提供连接测试和CCXT实例创建功能

✅ **Task api-2**: 真实数据获取（yfinance）
- 集成Yahoo Finance数据源（无需API密钥）
- 支持20+主流加密货币（BTC-USD, ETH-USD等）
- 支持所有时间框架（1m到1M）
- 遵循Yahoo Finance限制（1m最多7天，5m-30m最多60天等）
- 双模式支持：yfinance（默认）+ CCXT（可选）

✅ **Task api-3**: Telegram Bot API集成
- 修复初始化顺序：APIConfigManager在TelegramAlertsBot之前初始化
- 从环境变量读取TELEGRAM_BOT_TOKEN和TELEGRAM_CHAT_ID
- Monitoring页面集成Telegram配置状态和测试功能
- 支持fallback模式（未配置时输出到console）
- 提供配置指南（BotFather、userinfobot）

✅ **Task api-4**: 免费链上数据API集成（含数据来源透明性）
- **CoinGecko API集成**：30 req/min免费API，支持市场数据和10+主流币种
- **Blockchain.com API集成**：BTC专用真实链上数据（交易数、哈希率、难度）
- **数据来源透明性**：get_data_source_info()方法明确标记真实链上数据vs代理指标
- **UI数据质量警告**：On-Chain Data页面显示数据来源和质量评级
- **三层fallback策略**：Glassnode（可选）→ Blockchain.com（BTC）→ CoinGecko代理
- **用户教育**：清晰文档说明BTC=真实数据，其他币种=市场代理，避免误导

### Data Infrastructure Roadmap (Tasks 16-45)
✅ **Task 16**: Data lake layer design (raw/clean/feature/snapshots)
⏳ **Task 17**: Time-series database evaluation (ClickHouse vs TimescaleDB)
⏳ **Tasks 18-24**: Schema design (tick, orderbook, OHLCV, on-chain, features, ML training data)
⏳ **Task 25**: Data partitioning strategy (time + symbol)
⏳ **Task 26**: S3 object storage configuration (Replit integration)
⏳ **Task 27**: ETL/ELT templates and data contracts
⏳ **Tasks 28-29**: Real-time data collectors (WebSocket + REST with rate limits)
⏳ **Task 30**: Data validation scripts (time alignment, duplicates, nulls, anomalies)
⏳ **Task 31**: Prefect DAG pipeline orchestration
⏳ **Tasks 32-33**: Data monitoring and backup/recovery
⏳ **Tasks 34-35**: RBAC access control and unified time service
⏳ **Tasks 36-38**: Data dictionary, versioning, orderbook reconstruction
⏳ **Tasks 39-41**: Kafka streaming + ClickHouse integration
⏳ **Tasks 42-45**: Synthetic test data, cleaning pipeline, quality reports, retention policies

### Future Enhancements (Phase 4)
1. Enhanced ML explainability (SHAP integration when Python 3.12+ available)
2. Real exchange API key configuration and live capital deployment
3. Advanced portfolio rebalancing algorithms
4. Multi-timeframe strategy coordination
5. Automated hyperparameter optimization pipeline
6. Integration with external signal providers

## Development Notes
- All trading should start with paper trading before live capital
- Walk-forward analysis prevents overfitting
- Risk management is mandatory, not optional
- Commission and slippage must be included in backtests
- Never commit API keys to repository
