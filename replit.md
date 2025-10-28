# AI-Powered Crypto Trading System

## Project Overview
An automated cryptocurrency trading system with comprehensive backtesting, risk management, and paper trading capabilities. Built with Python and Streamlit, integrating multiple exchanges via CCXT.

## Recent Changes (October 28, 2025)

### 🎨 UI/UX Redesign (Latest)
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

## Phase 3 (Future Enhancements)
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
