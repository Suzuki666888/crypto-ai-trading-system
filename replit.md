# AI-Powered Crypto Trading System

## Project Overview
An automated cryptocurrency trading system with comprehensive backtesting, risk management, and paper trading capabilities. Built with Python and Streamlit, integrating multiple exchanges via CCXT.

## Recent Changes (October 28, 2025)
- Created complete MVP trading system
- Implemented data fetching module with CCXT (Binance, OKX, Bybit)
- Built feature engineering pipeline with technical indicators
- Developed vectorbt-based backtesting engine
- Implemented 3 trading strategies (Volume Breakout, Mean Reversion, Trend Following)
- Added comprehensive risk management module
- Created paper trading simulation engine
- Built multi-page Streamlit dashboard

## Project Architecture

### Modules Structure
```
modules/
├── data_fetcher.py       - Exchange integration and data retrieval
├── features.py           - Technical indicator calculations
├── strategies.py         - Trading strategy implementations
├── backtesting.py        - Vectorbt backtesting with walk-forward analysis
├── risk_management.py    - Position sizing and risk controls
└── paper_trading.py      - Simulated trading execution
```

### Dashboard Pages
1. **Home**: System overview and quick start guide
2. **Data Fetching**: Multi-exchange data retrieval with visualization
3. **Backtesting**: Strategy backtesting with performance metrics
4. **Strategy Analysis**: Walk-forward analysis and Monte Carlo simulation
5. **Paper Trading**: Simulated live trading environment
6. **Risk Management**: Risk parameter configuration and Kelly Criterion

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
- Paper trading mode
- Kelly Criterion position sizing
- Comprehensive risk management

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

## Next Phase Features (Not Yet Implemented)
1. On-chain data integration (Glassnode/Nansen)
2. ML models (LightGBM/XGBoost) with SHAP explainability
3. Live trading execution engine
4. Multi-strategy portfolio optimization
5. Real-time monitoring with alerts
6. Smart order routing (TWAP/VWAP)

## Development Notes
- All trading should start with paper trading before live capital
- Walk-forward analysis prevents overfitting
- Risk management is mandatory, not optional
- Commission and slippage must be included in backtests
- Never commit API keys to repository
