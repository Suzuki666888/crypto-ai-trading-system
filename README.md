# 🚀 AI-Powered Crypto Trading System

An automated cryptocurrency trading system with advanced backtesting, risk management, and paper trading capabilities built with Python and Streamlit.

## 📋 Overview

This system implements a complete automated trading infrastructure following industry best practices for quantitative trading. It provides data integration, feature engineering, multiple trading strategies, realistic backtesting, and paper trading simulation.

## 🎯 Features

### Data Layer
- **Multi-Exchange Support**: Binance, OKX, Bybit via CCXT
- **Historical Data**: OHLCV data with configurable timeframes
- **Real-time Integration**: Ready for live data streaming

### Feature Engineering
- **Technical Indicators**: 
  - Moving Averages (SMA, EMA)
  - RSI (Relative Strength Index)
  - MACD (Moving Average Convergence Divergence)
  - Bollinger Bands
  - Volume indicators (OBV, Volume Ratio)
  - ATR (Average True Range)
- **Price Features**: Returns, log returns, price changes

### Trading Strategies
1. **Volume Breakout**: Volume-based breakout with MA filter
2. **Mean Reversion**: Bollinger Bands-based mean reversion
3. **Trend Following**: Dual moving average crossover

### Backtesting Engine
- **Vectorbt Integration**: High-performance vectorized backtesting
- **Realistic Simulation**: Commission and slippage modeling
- **Walk-Forward Analysis**: Prevent overfitting with proper validation
- **Monte Carlo Simulation**: Risk assessment and stress testing
- **Comprehensive Metrics**: Returns, Sharpe ratio, drawdown, win rate, profit factor

### Risk Management
- **Position Sizing**: Kelly Criterion and fixed percentage
- **Stop Loss/Take Profit**: Configurable risk/reward ratios
- **Drawdown Control**: Maximum drawdown limits
- **Leverage Limits**: Position and leverage constraints

### Paper Trading
- **Simulated Execution**: Test strategies without real capital
- **Order Tracking**: Complete trade history
- **Portfolio Monitoring**: Real-time P&L tracking

## 🏗️ Architecture

```
├── modules/
│   ├── data_fetcher.py      # Exchange data integration
│   ├── features.py           # Technical indicator engineering
│   ├── strategies.py         # Trading strategy implementations
│   ├── backtesting.py        # Vectorbt backtesting engine
│   ├── risk_management.py    # Risk control and position sizing
│   └── paper_trading.py      # Paper trading simulation
├── app.py                    # Streamlit dashboard
└── .streamlit/
    └── config.toml           # Streamlit configuration
```

## 🚀 Getting Started

### Prerequisites
All dependencies are pre-installed:
- Python 3.11
- ccxt
- vectorbt
- pandas, numpy
- plotly
- streamlit
- ta (technical analysis)
- scikit-learn

### Running the Application
The application is already running and accessible through the webview.

## 📊 Usage Guide

### 1. Data Fetching
1. Navigate to **Data Fetching** page
2. Select exchange (Binance, OKX, or Bybit)
3. Enter trading pair (e.g., BTC/USDT)
4. Choose timeframe and historical period
5. Click **Fetch Data**

### 2. Backtesting
1. Go to **Backtesting** page
2. Select your fetched data
3. Choose a strategy and configure parameters
4. Set initial capital, commission, and slippage
5. Click **Run Backtest**
6. Analyze performance metrics and charts

### 3. Strategy Analysis
1. Navigate to **Strategy Analysis**
2. Run **Walk-Forward Analysis** for robust validation
3. Perform **Monte Carlo Simulation** for risk assessment
4. Review performance consistency across different periods

### 4. Paper Trading
1. Go to **Paper Trading** page
2. Execute simulated trades
3. Monitor positions and portfolio value
4. Review trade history

### 5. Risk Management
1. Visit **Risk Management** page
2. Configure risk parameters
3. Calculate position sizes
4. Set stop-loss and take-profit levels
5. Use Kelly Criterion for optimal sizing

## 📈 Strategy Descriptions

### Volume Breakout Strategy
**Logic**: Enters positions when volume exceeds threshold with MA confirmation
- **Long Entry**: High volume + Price above MA + RSI oversold
- **Short Entry**: High volume + Price below MA + RSI overbought
- **Parameters**: Volume threshold, MA period

### Mean Reversion Strategy
**Logic**: Trades price reversals at Bollinger Band extremes
- **Long Entry**: Price at lower BB + RSI oversold
- **Short Entry**: Price at upper BB + RSI overbought
- **Parameters**: BB period, BB standard deviation

### Trend Following Strategy
**Logic**: Follows trends using MA crossovers
- **Long Entry**: Fast MA crosses above slow MA
- **Short Entry**: Fast MA crosses below slow MA
- **Parameters**: Fast MA period, slow MA period

## 🛡️ Risk Management Best Practices

1. **Position Sizing**: Never risk more than 1-2% per trade
2. **Diversification**: Don't put all capital in one position
3. **Stop Losses**: Always use stop losses to limit downside
4. **Drawdown Limits**: Stop trading if max drawdown is reached
5. **Backtesting**: Thoroughly backtest before live trading
6. **Walk-Forward**: Validate strategies out-of-sample
7. **Paper Trading**: Test in simulation before real capital

## ⚠️ Important Notes

### Security
- Never commit API keys to repositories
- Use environment variables for sensitive data
- Implement proper key rotation
- Use separate accounts for testing

### Before Live Trading
1. ✅ Complete thorough backtesting
2. ✅ Run walk-forward analysis
3. ✅ Test in paper trading mode
4. ✅ Start with minimal capital
5. ✅ Monitor closely for issues
6. ✅ Have kill switches ready

### Common Pitfalls to Avoid
- ❌ Overfitting to historical data
- ❌ Ignoring transaction costs
- ❌ Using look-ahead bias
- ❌ Insufficient out-of-sample testing
- ❌ Ignoring slippage and liquidity
- ❌ Over-leveraging positions

## 📚 Technical Details

### Backtesting Methodology
- **Vectorized Execution**: High-performance NumPy/Numba operations
- **Realistic Costs**: Commission and slippage included
- **No Look-Ahead Bias**: Strict temporal ordering
- **Walk-Forward Validation**: Training and testing separation

### Performance Metrics
- **Total Return**: Cumulative portfolio return
- **Sharpe Ratio**: Risk-adjusted return metric
- **Maximum Drawdown**: Largest peak-to-trough decline
- **Win Rate**: Percentage of profitable trades
- **Profit Factor**: Ratio of gross profits to gross losses

## 🔮 Future Enhancements

### Phase 2: Multi-Strategy Portfolio
- Strategy correlation analysis
- Portfolio optimization
- Dynamic strategy allocation
- Risk aggregation across strategies

### Phase 3: ML Integration
- Feature importance analysis (SHAP)
- Gradient Boosting models (LightGBM)
- LSTM for time series prediction
- Reinforcement learning for execution

### Phase 4: On-Chain Data
- Whale wallet tracking
- Exchange flow analysis
- Smart contract metrics
- Sentiment indicators

### Phase 5: Live Trading
- WebSocket real-time data
- Smart order routing (TWAP/VWAP)
- Order management system
- Production monitoring (Prometheus/Grafana)
- Telegram alerts

## 📖 References

This system follows best practices from:
- Quantitative trading methodology
- Institutional risk management
- High-frequency trading infrastructure
- Academic research on backtesting

## ⚖️ Disclaimer

**FOR EDUCATIONAL PURPOSES ONLY**

Cryptocurrency trading carries significant risk. This software is provided as-is for educational and research purposes. Always:
- Understand the risks before trading
- Never invest more than you can afford to lose
- Consult with financial advisors
- Comply with local regulations
- Test thoroughly before using real capital

The developers assume no liability for financial losses incurred using this system.

## 📝 License

This project is provided for educational purposes.
