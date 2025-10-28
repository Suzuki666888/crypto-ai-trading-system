import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import numpy as np

from modules.data_fetcher import DataFetcher
from modules.features import FeatureEngineering
from modules.strategies import VolumeBreakoutStrategy, MeanReversionStrategy, TrendFollowingStrategy
from modules.backtesting import BacktestEngine
from modules.risk_management import RiskManager
from modules.paper_trading import PaperTradingEngine

st.set_page_config(
    page_title="AI Crypto Trading System",
    page_icon="📈",
    layout="wide"
)

if 'data_cache' not in st.session_state:
    st.session_state.data_cache = {}
if 'paper_trading' not in st.session_state:
    st.session_state.paper_trading = PaperTradingEngine()

def main():
    st.sidebar.title("📊 Navigation")
    page = st.sidebar.radio(
        "Select Page",
        ["🏠 Home", "📥 Data Fetching", "🧪 Backtesting", "📊 Strategy Analysis", "💼 Paper Trading", "⚙️ Risk Management"]
    )
    
    if page == "🏠 Home":
        show_home()
    elif page == "📥 Data Fetching":
        show_data_fetching()
    elif page == "🧪 Backtesting":
        show_backtesting()
    elif page == "📊 Strategy Analysis":
        show_strategy_analysis()
    elif page == "💼 Paper Trading":
        show_paper_trading()
    elif page == "⚙️ Risk Management":
        show_risk_management()

def show_home():
    st.title("🚀 AI-Powered Crypto Trading System")
    st.markdown("### Automated Trading with Advanced Backtesting & Risk Management")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("**📥 Data Layer**\n\nMulti-exchange integration (Binance, OKX, Bybit) with CCXT for historical OHLCV data")
    
    with col2:
        st.success("**🧪 Backtesting**\n\nVectorbt-powered backtesting with realistic slippage, commissions & walk-forward validation")
    
    with col3:
        st.warning("**⚡ Strategies**\n\n3 built-in strategies: Volume Breakout, Mean Reversion, Trend Following")
    
    st.markdown("---")
    st.markdown("### 🎯 System Features")
    
    features = {
        "Data Integration": "Real-time & historical data from major exchanges",
        "Feature Engineering": "Technical indicators (MA, RSI, MACD, Bollinger Bands, Volume)",
        "Backtesting Engine": "High-performance vectorized backtesting with realistic market simulation",
        "Risk Management": "Position sizing, stop-loss, max drawdown controls",
        "Paper Trading": "Simulate live trading without real capital",
        "Walk-Forward Analysis": "Prevent overfitting with proper validation"
    }
    
    for feature, description in features.items():
        st.markdown(f"**{feature}**: {description}")
    
    st.markdown("---")
    st.markdown("### 📚 Quick Start Guide")
    st.markdown("""
    1. **Data Fetching**: Fetch historical data from your preferred exchange
    2. **Backtesting**: Run backtests with different strategies and parameters
    3. **Strategy Analysis**: Analyze strategy performance with detailed metrics
    4. **Paper Trading**: Test strategies in paper trading mode
    5. **Risk Management**: Configure risk parameters and position sizing
    """)

def show_data_fetching():
    st.title("📥 Data Fetching")
    
    col1, col2 = st.columns(2)
    
    with col1:
        exchange = st.selectbox("Select Exchange", ["binance", "okx", "bybit"])
        symbol = st.text_input("Trading Pair", "BTC/USDT")
    
    with col2:
        timeframe = st.selectbox("Timeframe", ["1m", "5m", "15m", "1h", "4h", "1d"])
        days_back = st.slider("Days of Historical Data", 1, 365, 30)
    
    if st.button("Fetch Data", type="primary"):
        with st.spinner(f"Fetching data from {exchange}..."):
            try:
                fetcher = DataFetcher()
                since = datetime.now() - timedelta(days=days_back)
                df = fetcher.fetch_ohlcv(exchange, symbol, timeframe, since)
                
                df = FeatureEngineering.add_all_features(df)
                
                st.session_state.data_cache[symbol] = df
                
                st.success(f"Successfully fetched {len(df)} candles")
                
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Data Points", len(df))
                col2.metric("Start Date", df.index[0].strftime("%Y-%m-%d"))
                col3.metric("End Date", df.index[-1].strftime("%Y-%m-%d"))
                col4.metric("Features", len(df.columns))
                
                st.markdown("### 📊 Price Chart")
                fig = go.Figure(data=[go.Candlestick(
                    x=df.index,
                    open=df['open'],
                    high=df['high'],
                    low=df['low'],
                    close=df['close']
                )])
                fig.update_layout(title=f"{symbol} Price Chart", xaxis_title="Date", yaxis_title="Price", height=500)
                st.plotly_chart(fig, use_container_width=True)
                
                st.markdown("### 📈 Volume Chart")
                fig_volume = go.Figure(data=[go.Bar(x=df.index, y=df['volume'])])
                fig_volume.update_layout(title="Volume", xaxis_title="Date", yaxis_title="Volume", height=300)
                st.plotly_chart(fig_volume, use_container_width=True)
                
                st.markdown("### 📋 Recent Data")
                st.dataframe(df.tail(20), use_container_width=True)
                
            except Exception as e:
                st.error(f"Error fetching data: {str(e)}")

def show_backtesting():
    st.title("🧪 Backtesting Engine")
    
    if not st.session_state.data_cache:
        st.warning("⚠️ Please fetch data first from the Data Fetching page")
        return
    
    symbol = st.selectbox("Select Symbol", list(st.session_state.data_cache.keys()))
    df = st.session_state.data_cache[symbol]
    
    st.markdown("### Strategy Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        strategy_type = st.selectbox(
            "Select Strategy",
            ["Volume Breakout", "Mean Reversion", "Trend Following"]
        )
    
    with col2:
        initial_capital = st.number_input("Initial Capital", 1000, 1000000, 10000)
    
    if strategy_type == "Volume Breakout":
        col1, col2 = st.columns(2)
        with col1:
            volume_threshold = st.slider("Volume Threshold", 1.0, 5.0, 2.0, 0.1)
        with col2:
            ma_period = st.slider("MA Period", 10, 200, 50)
        strategy = VolumeBreakoutStrategy(volume_threshold, ma_period)
    
    elif strategy_type == "Mean Reversion":
        col1, col2 = st.columns(2)
        with col1:
            bb_period = st.slider("BB Period", 10, 50, 20)
        with col2:
            bb_std = st.slider("BB Std Dev", 1, 3, 2)
        strategy = MeanReversionStrategy(bb_period, bb_std)
    
    else:
        col1, col2 = st.columns(2)
        with col1:
            fast_ma = st.slider("Fast MA", 5, 50, 20)
        with col2:
            slow_ma = st.slider("Slow MA", 20, 200, 50)
        strategy = TrendFollowingStrategy(fast_ma, slow_ma)
    
    col1, col2 = st.columns(2)
    with col1:
        commission = st.number_input("Commission (%)", 0.0, 1.0, 0.1, 0.01) / 100
    with col2:
        slippage = st.number_input("Slippage (%)", 0.0, 1.0, 0.05, 0.01) / 100
    
    if st.button("Run Backtest", type="primary"):
        with st.spinner("Running backtest..."):
            try:
                positions = strategy.generate_positions(df)
                
                backtest_engine = BacktestEngine(initial_capital, commission, slippage)
                portfolio = backtest_engine.run_backtest(df, positions)
                metrics = backtest_engine.calculate_metrics(portfolio)
                
                st.markdown("### 📊 Performance Metrics")
                
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Total Return", f"{metrics['Total Return (%)']:.2f}%")
                col2.metric("Sharpe Ratio", f"{metrics['Sharpe Ratio']:.2f}")
                col3.metric("Max Drawdown", f"{metrics['Max Drawdown (%)']:.2f}%")
                col4.metric("Win Rate", f"{metrics['Win Rate (%)']:.2f}%")
                
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Total Trades", int(metrics['Total Trades']))
                col2.metric("Profit Factor", f"{metrics['Profit Factor']:.2f}")
                col3.metric("Final Value", f"${metrics['Final Portfolio Value']:.2f}")
                col4.metric("Total PnL", f"${metrics['Total PnL']:.2f}")
                
                st.markdown("### 📈 Portfolio Value Over Time")
                portfolio_value = portfolio.value()
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=portfolio_value.index, y=portfolio_value.values, 
                                        mode='lines', name='Portfolio Value'))
                fig.update_layout(title="Portfolio Value", xaxis_title="Date", yaxis_title="Value ($)", height=400)
                st.plotly_chart(fig, use_container_width=True)
                
                st.markdown("### 📉 Drawdown")
                drawdown = portfolio.drawdown() * 100
                fig_dd = go.Figure()
                fig_dd.add_trace(go.Scatter(x=drawdown.index, y=drawdown.values, 
                                           fill='tozeroy', name='Drawdown'))
                fig_dd.update_layout(title="Drawdown Over Time", xaxis_title="Date", yaxis_title="Drawdown (%)", height=300)
                st.plotly_chart(fig_dd, use_container_width=True)
                
                if metrics['Total Trades'] > 0:
                    st.markdown("### 💰 Trade Analysis")
                    trades_df = portfolio.trades.records_readable
                    st.dataframe(trades_df, use_container_width=True)
                
            except Exception as e:
                st.error(f"Error running backtest: {str(e)}")
                st.exception(e)

def show_strategy_analysis():
    st.title("📊 Strategy Analysis")
    
    if not st.session_state.data_cache:
        st.warning("⚠️ Please fetch data first from the Data Fetching page")
        return
    
    symbol = st.selectbox("Select Symbol", list(st.session_state.data_cache.keys()))
    df = st.session_state.data_cache[symbol]
    
    st.markdown("### Walk-Forward Analysis")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        train_periods = st.number_input("Train Periods", 50, 500, 100)
    with col2:
        test_periods = st.number_input("Test Periods", 10, 100, 20)
    with col3:
        strategy_type = st.selectbox("Strategy", ["Volume Breakout", "Mean Reversion", "Trend Following"])
    
    if st.button("Run Walk-Forward Analysis", type="primary"):
        with st.spinner("Running walk-forward analysis..."):
            try:
                if strategy_type == "Volume Breakout":
                    strategy = VolumeBreakoutStrategy()
                elif strategy_type == "Mean Reversion":
                    strategy = MeanReversionStrategy()
                else:
                    strategy = TrendFollowingStrategy()
                
                backtest_engine = BacktestEngine()
                results_df = backtest_engine.walk_forward_analysis(df, strategy, train_periods, test_periods)
                
                st.markdown("### 📊 Walk-Forward Results")
                st.dataframe(results_df, use_container_width=True)
                
                st.markdown("### 📈 Performance Over Time")
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=results_df['end_date'], y=results_df['Total Return (%)'],
                                        mode='lines+markers', name='Returns'))
                fig.update_layout(title="Returns per Period", xaxis_title="Date", yaxis_title="Return (%)")
                st.plotly_chart(fig, use_container_width=True)
                
                avg_return = results_df['Total Return (%)'].mean()
                avg_sharpe = results_df['Sharpe Ratio'].mean()
                avg_drawdown = results_df['Max Drawdown (%)'].mean()
                
                col1, col2, col3 = st.columns(3)
                col1.metric("Avg Return", f"{avg_return:.2f}%")
                col2.metric("Avg Sharpe", f"{avg_sharpe:.2f}")
                col3.metric("Avg Max DD", f"{avg_drawdown:.2f}%")
                
            except Exception as e:
                st.error(f"Error running analysis: {str(e)}")
                st.exception(e)
    
    st.markdown("---")
    st.markdown("### 🎲 Monte Carlo Simulation")
    
    if st.button("Run Monte Carlo Simulation"):
        with st.spinner("Running simulation..."):
            try:
                returns = df['returns'].dropna()
                backtest_engine = BacktestEngine()
                simulations = backtest_engine.monte_carlo_simulation(returns, n_simulations=100)
                
                fig = go.Figure()
                for i in range(min(50, simulations.shape[1])):
                    fig.add_trace(go.Scatter(y=simulations.iloc[:, i], mode='lines',
                                           opacity=0.3, showlegend=False))
                
                fig.update_layout(title="Monte Carlo Simulation (50 paths)", 
                                 xaxis_title="Periods", yaxis_title="Cumulative Return")
                st.plotly_chart(fig, use_container_width=True)
                
                final_values = simulations.iloc[-1, :]
                col1, col2, col3 = st.columns(3)
                col1.metric("5th Percentile", f"{np.percentile(final_values, 5):.2f}")
                col2.metric("Median", f"{np.median(final_values):.2f}")
                col3.metric("95th Percentile", f"{np.percentile(final_values, 95):.2f}")
                
            except Exception as e:
                st.error(f"Error running Monte Carlo: {str(e)}")

def show_paper_trading():
    st.title("💼 Paper Trading Simulation")
    
    if not st.session_state.data_cache:
        st.warning("⚠️ Please fetch data first from the Data Fetching page")
        return
    
    paper_engine = st.session_state.paper_trading
    
    current_prices = {}
    for symbol in st.session_state.data_cache.keys():
        df = st.session_state.data_cache[symbol]
        current_prices[symbol] = df['close'].iloc[-1]
    
    status = paper_engine.get_portfolio_status(current_prices)
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Cash", f"${paper_engine.current_capital:.2f}")
    with col2:
        st.metric("Total Value", f"${status['total_value']:.2f}", 
                 delta=f"{status['pnl_pct']:.2f}%")
    
    st.markdown("### 📝 Execute Trade")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        symbol = st.selectbox("Symbol", list(st.session_state.data_cache.keys()))
    with col2:
        action = st.selectbox("Action", ["buy", "sell"])
    with col3:
        quantity = st.number_input("Quantity", 0.0, 1000.0, 0.1, 0.01)
    with col4:
        df = st.session_state.data_cache[symbol]
        current_price = df['close'].iloc[-1]
        price = st.number_input("Price", 0.0, 1000000.0, float(current_price))
    
    if st.button("Execute Trade", type="primary"):
        trade = paper_engine.execute_trade(symbol, action, quantity, price, datetime.now())
        if trade['status'] == 'executed':
            st.success(f"Trade executed: {action.upper()} {quantity} {symbol} @ ${price:.2f}")
        else:
            st.error(f"Trade rejected: {trade['reason']}")
    
    st.markdown("### 📊 Current Positions")
    if status['positions']:
        positions_df = pd.DataFrame([
            {
                'Symbol': symbol,
                'Quantity': data['quantity'],
                'Avg Price': f"${data['avg_price']:.2f}",
                'Current Price': f"${data.get('current_price', data['avg_price']):.2f}",
                'Unrealized PnL': f"${data.get('unrealized_pnl', 0):.2f}",
                'Entry Time': data['entry_time']
            }
            for symbol, data in status['positions'].items()
        ])
        st.dataframe(positions_df, use_container_width=True)
    else:
        st.info("No open positions")
    
    st.markdown("### 📜 Trade History")
    trade_history = paper_engine.get_trade_history()
    if not trade_history.empty:
        st.dataframe(trade_history, use_container_width=True)
    else:
        st.info("No trades yet")
    
    st.markdown("### 📈 Portfolio History")
    portfolio_history = paper_engine.get_portfolio_history()
    if not portfolio_history.empty:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=portfolio_history['timestamp'], 
                                y=portfolio_history['total_value'],
                                mode='lines', name='Total Value'))
        fig.update_layout(title="Portfolio Value Over Time", xaxis_title="Time", yaxis_title="Value ($)")
        st.plotly_chart(fig, use_container_width=True)
    
    if st.button("Reset Paper Trading", type="secondary"):
        paper_engine.reset()
        st.success("Paper trading account reset")
        st.rerun()

def show_risk_management():
    st.title("⚙️ Risk Management")
    
    st.markdown("### Risk Parameters Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        max_position_size = st.slider("Max Position Size (%)", 1, 50, 10) / 100
        max_drawdown = st.slider("Max Drawdown (%)", 5, 50, 20) / 100
        stop_loss_pct = st.slider("Stop Loss (%)", 1, 20, 5) / 100
    
    with col2:
        take_profit_pct = st.slider("Take Profit (%)", 1, 50, 10) / 100
        max_leverage = st.slider("Max Leverage", 1.0, 10.0, 1.0, 0.5)
        risk_per_trade = st.slider("Risk per Trade (%)", 0.5, 10.0, 2.0, 0.5) / 100
    
    risk_manager = RiskManager(
        max_position_size=max_position_size,
        max_drawdown=max_drawdown,
        stop_loss_pct=stop_loss_pct,
        take_profit_pct=take_profit_pct,
        max_leverage=max_leverage
    )
    
    st.markdown("### 📊 Risk Calculations")
    
    portfolio_value = st.number_input("Portfolio Value ($)", 1000, 1000000, 10000)
    
    position_size = risk_manager.calculate_position_size(portfolio_value, risk_per_trade)
    
    col1, col2 = st.columns(2)
    col1.metric("Recommended Position Size", f"${position_size:.2f}")
    col2.metric("Max Allowed Position", f"${portfolio_value * max_position_size:.2f}")
    
    st.markdown("### 🎯 Stop Loss & Take Profit Levels")
    
    entry_price = st.number_input("Entry Price", 0.0, 1000000.0, 100.0)
    position_type = st.radio("Position Type", ["long", "short"])
    
    stop_loss = risk_manager.apply_stop_loss(entry_price, position_type)
    take_profit = risk_manager.apply_take_profit(entry_price, position_type)
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Entry Price", f"${entry_price:.2f}")
    col2.metric("Stop Loss", f"${stop_loss:.2f}", delta=f"{((stop_loss - entry_price) / entry_price * 100):.2f}%")
    col3.metric("Take Profit", f"${take_profit:.2f}", delta=f"{((take_profit - entry_price) / entry_price * 100):.2f}%")
    
    st.markdown("### 📉 Kelly Criterion Calculator")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        win_rate = st.slider("Win Rate (%)", 0, 100, 55) / 100
    with col2:
        avg_win = st.number_input("Avg Win ($)", 0.0, 10000.0, 150.0)
    with col3:
        avg_loss = st.number_input("Avg Loss ($)", 0.0, 10000.0, 100.0)
    
    kelly_pct = risk_manager.calculate_kelly_criterion(win_rate, avg_win, avg_loss)
    
    st.info(f"**Kelly Criterion suggests: {kelly_pct * 100:.2f}% of portfolio per trade**")
    st.caption("Note: Kelly Criterion is aggressive. Using 0.5x Kelly is recommended.")

if __name__ == "__main__":
    main()
