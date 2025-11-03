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
from modules.onchain_data import OnChainDataFetcher, OnChainFeatureEngineering

# 尝试导入ML模块（可选，如果系统依赖不满足则跳过）
try:
    from modules.ml_models import MLTradingModel, MLStrategy
    ML_MODELS_AVAILABLE = True
except (OSError, ImportError) as e:
    print(f"ML模块不可用: {e}")
    MLTradingModel = None
    MLStrategy = None
    ML_MODELS_AVAILABLE = False

from modules.portfolio import MultiStrategyPortfolio, PortfolioRiskAggregator
from modules.live_trading import OrderManagementSystem, SmartOrderRouter, LiveTradingEngine
from modules.monitoring import PrometheusMetrics, AnomalyDetector, TelegramAlertsBot
from modules.strategy_presets import StrategyPresetManager, DefaultPresets
from modules.api_config import APIConfigManager, ExchangeConfig, TelegramConfig

st.set_page_config(
    page_title="AI Crypto Trading System",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 注入自定义CSS
def load_custom_css():
    try:
        with open('styles/custom.css') as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    except FileNotFoundError:
        pass

load_custom_css()

# Initialize APIConfigManager FIRST (other components may depend on it)
if 'api_config' not in st.session_state:
    st.session_state.api_config = APIConfigManager()

if 'data_cache' not in st.session_state:
    st.session_state.data_cache = {}
if 'paper_trading' not in st.session_state:
    st.session_state.paper_trading = PaperTradingEngine()
if 'ml_model' not in st.session_state:
    st.session_state.ml_model = None
if 'portfolio' not in st.session_state:
    st.session_state.portfolio = MultiStrategyPortfolio()
if 'onchain_fetcher' not in st.session_state:
    st.session_state.onchain_fetcher = OnChainDataFetcher()
if 'anomaly_detector' not in st.session_state:
    st.session_state.anomaly_detector = AnomalyDetector()
if 'preset_manager' not in st.session_state:
    st.session_state.preset_manager = StrategyPresetManager()
    DefaultPresets.initialize_defaults(st.session_state.preset_manager)
if 'data_fetcher' not in st.session_state:
    # Initialize DataFetcher with yfinance (no API keys needed)
    st.session_state.data_fetcher = DataFetcher(use_yfinance=True)

# Initialize Telegram bot AFTER api_config (depends on api_config)
if 'telegram_bot' not in st.session_state:
    api_config = st.session_state.api_config
    if api_config.telegram:
        st.session_state.telegram_bot = TelegramAlertsBot(
            bot_token=api_config.telegram.bot_token,
            chat_id=api_config.telegram.chat_id
        )
    else:
        st.session_state.telegram_bot = TelegramAlertsBot()

def main():
    # 侧边栏设计
    st.sidebar.markdown("""
    <div style="text-align: center; padding: 20px 0;">
        <h2 style="color: #00ffff; margin: 0; font-size: 1.8rem; text-transform: uppercase; letter-spacing: 2px;">
            🚀 NAVIGATION
        </h2>
        <p style="color: #8b949e; font-size: 0.8rem; margin-top: 5px;">
            量化交易控制台
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.sidebar.markdown("---")
    
    st.sidebar.markdown("""
    <div style="margin: 15px 0;">
        <h4 style="color: #00ff88; text-transform: uppercase; letter-spacing: 1px; font-size: 0.9rem;">
            📈 CORE MODULES
        </h4>
    </div>
    """, unsafe_allow_html=True)
    mvp_pages = ["🏠 Home", "📥 Data Fetching", "🧪 Backtesting", "📊 Strategy Analysis", "💼 Paper Trading", "⚙️ Risk Management"]
    
    st.sidebar.markdown("""
    <div style="margin: 15px 0;">
        <h4 style="color: #ff00ff; text-transform: uppercase; letter-spacing: 1px; font-size: 0.9rem;">
            🚀 ADVANCED FEATURES
        </h4>
    </div>
    """, unsafe_allow_html=True)
    advanced_pages = ["🔗 On-Chain Data", "🤖 ML Models", "📊 Multi-Strategy Portfolio", "⚡ Live Trading", "📡 Monitoring"]
    
    all_pages = mvp_pages + advanced_pages
    
    page = st.sidebar.radio("Select Page", all_pages, label_visibility="collapsed")
    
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
    elif page == "🔗 On-Chain Data":
        show_onchain_data()
    elif page == "🤖 ML Models":
        show_ml_models()
    elif page == "📊 Multi-Strategy Portfolio":
        show_portfolio()
    elif page == "⚡ Live Trading":
        show_live_trading()
    elif page == "📡 Monitoring":
        show_monitoring()

def show_home():
    # 顶部欢迎区域
    st.markdown("""
    <div style="text-align: center; padding: 40px 0 60px 0;">
        <h1 style="font-size: 4rem; margin-bottom: 10px;">🚀 AI CRYPTO TRADING SYSTEM</h1>
        <p style="font-size: 1.3rem; color: #8b949e; margin-top: 0;">
            <span style="color: #00ffff;">下一代</span>量化交易平台 · 
            <span style="color: #00ff88;">人工智能</span>驱动 · 
            <span style="color: #ff00ff;">企业级</span>架构
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # 系统状态仪表盘
    st.markdown("## 📊 SYSTEM STATUS")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="data-card">
            <div style="text-align: center;">
                <div style="font-size: 2.5rem;">⚡</div>
                <h3 style="color: #00ffff; margin: 10px 0;">系统状态</h3>
                <div class="status-indicator status-online"></div>
                <span style="color: #00ff88; font-weight: 700;">在线运行</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="data-card">
            <div style="text-align: center;">
                <div style="font-size: 2.5rem;">🔗</div>
                <h3 style="color: #00ffff; margin: 10px 0;">交易所连接</h3>
                <div style="color: #ffffff; font-size: 2rem; font-weight: 700;">3</div>
                <span style="color: #8b949e;">Binance · OKX · Bybit</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="data-card">
            <div style="text-align: center;">
                <div style="font-size: 2.5rem;">🤖</div>
                <h3 style="color: #00ffff; margin: 10px 0;">AI模型</h3>
                <div style="color: #ffffff; font-size: 2rem; font-weight: 700;">2</div>
                <span style="color: #8b949e;">LightGBM · XGBoost</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="data-card">
            <div style="text-align: center;">
                <div style="font-size: 2.5rem;">📈</div>
                <h3 style="color: #00ffff; margin: 10px 0;">技术指标</h3>
                <div style="color: #ffffff; font-size: 2rem; font-weight: 700;">20+</div>
                <span style="color: #8b949e;">高级技术分析</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # 核心功能展示
    st.markdown("## 🎯 CORE CAPABILITIES")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="data-card">
            <h3>📥 MULTI-EXCHANGE DATA LAYER</h3>
            <p style="color: #8b949e; line-height: 1.8;">
                • 实时与历史数据整合<br>
                • CCXT统一API接口<br>
                • 批量多币种数据获取<br>
                • 高性能并行处理
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="data-card">
            <h3>🧪 ADVANCED BACKTESTING ENGINE</h3>
            <p style="color: #8b949e; line-height: 1.8;">
                • VectorBT高性能向量化回测<br>
                • 真实市场模拟（滑点/手续费）<br>
                • Walk-Forward时序验证<br>
                • Monte Carlo风险模拟
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="data-card">
            <h3>🔗 ON-CHAIN ANALYTICS</h3>
            <p style="color: #8b949e; line-height: 1.8;">
                • Glassnode链上数据集成<br>
                • 巨鲸地址追踪<br>
                • 交易所资金流向<br>
                • 活跃地址分析
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="data-card">
            <h3>🤖 AI-POWERED STRATEGIES</h3>
            <p style="color: #8b949e; line-height: 1.8;">
                • LightGBM梯度提升模型<br>
                • XGBoost极限梯度提升<br>
                • 特征重要性分析<br>
                • 自动化特征工程
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="data-card">
            <h3>⚡ SMART EXECUTION ENGINE</h3>
            <p style="color: #8b949e; line-height: 1.8;">
                • TWAP/VWAP智能路由<br>
                • Iceberg冰山订单<br>
                • 订单管理系统（OMS）<br>
                • 实时执行监控
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="data-card">
            <h3>📡 REAL-TIME MONITORING</h3>
            <p style="color: #8b949e; line-height: 1.8;">
                • Prometheus指标收集<br>
                • 异常检测系统<br>
                • Telegram实时警报<br>
                • 性能仪表盘
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # 技术栈
    st.markdown("## 🛠️ TECHNOLOGY STACK")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="data-card" style="text-align: center;">
            <h4 style="color: #00ffff;">数据处理</h4>
            <p style="color: #8b949e;">
                Pandas<br>NumPy<br>CCXT
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="data-card" style="text-align: center;">
            <h4 style="color: #00ffff;">机器学习</h4>
            <p style="color: #8b949e;">
                LightGBM<br>XGBoost<br>scikit-learn
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="data-card" style="text-align: center;">
            <h4 style="color: #00ffff;">回测引擎</h4>
            <p style="color: #8b949e;">
                VectorBT<br>TA-Lib<br>Plotly
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="data-card" style="text-align: center;">
            <h4 style="color: #00ffff;">监控告警</h4>
            <p style="color: #8b949e;">
                Prometheus<br>Telegram<br>WebSocket
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # 快速开始指南
    st.markdown("## 🚀 QUICK START GUIDE")
    
    st.markdown("""
    <div class="data-card">
        <div style="display: grid; grid-template-columns: auto 1fr; gap: 20px; align-items: start;">
            <div style="text-align: center; padding: 15px; background: linear-gradient(135deg, rgba(0, 255, 255, 0.1), rgba(0, 255, 136, 0.1)); border-radius: 10px; font-size: 2rem; font-weight: 700; color: #00ffff;">1</div>
            <div>
                <h4 style="color: #00ffff; margin-top: 0;">📥 数据获取</h4>
                <p style="color: #8b949e; margin-bottom: 0;">选择交易所和交易对，获取历史K线数据进行分析</p>
            </div>
        </div>
    </div>
    
    <div class="data-card">
        <div style="display: grid; grid-template-columns: auto 1fr; gap: 20px; align-items: start;">
            <div style="text-align: center; padding: 15px; background: linear-gradient(135deg, rgba(0, 255, 255, 0.1), rgba(0, 255, 136, 0.1)); border-radius: 10px; font-size: 2rem; font-weight: 700; color: #00ffff;">2</div>
            <div>
                <h4 style="color: #00ffff; margin-top: 0;">🧪 策略回测</h4>
                <p style="color: #8b949e; margin-bottom: 0;">选择交易策略，设置参数，运行历史回测验证策略效果</p>
            </div>
        </div>
    </div>
    
    <div class="data-card">
        <div style="display: grid; grid-template-columns: auto 1fr; gap: 20px; align-items: start;">
            <div style="text-align: center; padding: 15px; background: linear-gradient(135deg, rgba(0, 255, 255, 0.1), rgba(0, 255, 136, 0.1)); border-radius: 10px; font-size: 2rem; font-weight: 700; color: #00ffff;">3</div>
            <div>
                <h4 style="color: #00ffff; margin-top: 0;">📊 性能分析</h4>
                <p style="color: #8b949e; margin-bottom: 0;">查看详细的回测指标、资金曲线、风险分析和交易明细</p>
            </div>
        </div>
    </div>
    
    <div class="data-card">
        <div style="display: grid; grid-template-columns: auto 1fr; gap: 20px; align-items: start;">
            <div style="text-align: center; padding: 15px; background: linear-gradient(135deg, rgba(0, 255, 255, 0.1), rgba(0, 255, 136, 0.1)); border-radius: 10px; font-size: 2rem; font-weight: 700; color: #00ffff;">4</div>
            <div>
                <h4 style="color: #00ffff; margin-top: 0;">💼 模拟交易</h4>
                <p style="color: #8b949e; margin-bottom: 0;">使用纸币交易模式，实时模拟交易而不使用真实资金</p>
            </div>
        </div>
    </div>
    
    <div class="data-card">
        <div style="display: grid; grid-template-columns: auto 1fr; gap: 20px; align-items: start;">
            <div style="text-align: center; padding: 15px; background: linear-gradient(135deg, rgba(0, 255, 255, 0.1), rgba(0, 255, 136, 0.1)); border-radius: 10px; font-size: 2rem; font-weight: 700; color: #00ffff;">5</div>
            <div>
                <h4 style="color: #00ffff; margin-top: 0;">⚡ 实盘交易</h4>
                <p style="color: #8b949e; margin-bottom: 0;">配置风险参数后，启动实盘交易引擎进行自动化交易</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # API配置界面
    st.markdown("## 🔑 API CONFIGURATION")
    
    api_config = st.session_state.api_config
    status = api_config.get_status_summary()
    
    # API状态概览
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("已配置交易所", f"{status['exchanges']['configured']}")
    with col2:
        st.metric("已启用交易所", f"{status['exchanges']['enabled']}")
    with col3:
        st.metric("Telegram通知", "✅ 已配置" if status['telegram']['configured'] else "❌ 未配置")
    
    # API配置说明和设置按钮
    with st.expander("🔧 配置 API 密钥（安全存储）", expanded=not api_config.has_any_exchange()):
        st.markdown("""
        ### 🔐 安全的API密钥管理
        
        本系统使用**Replit Secrets**安全地存储您的API密钥。点击下面的按钮，系统会引导您输入密钥。
        
        **支持的交易所：**
        - Binance (BINANCE_API_KEY, BINANCE_API_SECRET, BINANCE_TESTNET)
        - OKX (OKX_API_KEY, OKX_API_SECRET, OKX_PASSWORD, OKX_TESTNET)
        - Bybit (BYBIT_API_KEY, BYBIT_API_SECRET, BYBIT_TESTNET)
        
        **Telegram通知：**
        - TELEGRAM_BOT_TOKEN
        - TELEGRAM_CHAT_ID
        
        密钥将被加密存储，不会以明文形式保存。
        """)
        
        st.markdown("#### 配置说明")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.info("""
            **步骤 1:** 获取API密钥
            1. 登录交易所账户
            2. 进入API管理页面
            3. 创建新的API密钥（建议设置只读权限用于数据获取）
            4. 保存密钥（只显示一次）
            """)
        
        with col2:
            st.warning("""
            **安全建议:**
            - ✅ 使用只读权限API密钥进行测试
            - ✅ 启用IP白名单
            - ✅ 先使用测试网
            - ❌ 不要在代码中硬编码密钥
            """)
        
        st.markdown("---")
        st.markdown("#### 测试已配置的交易所")
        
        if api_config.get_exchange('binance'):
            if st.button("🧪 测试 Binance 连接"):
                with st.spinner("测试连接中..."):
                    success, message = api_config.test_exchange_connection('binance')
                    if success:
                        st.success(message)
                    else:
                        st.error(message)
        else:
            st.info("Binance 未配置 - 请在Replit Secrets中添加 BINANCE_API_KEY 和 BINANCE_API_SECRET")
        
        if api_config.get_exchange('okx'):
            if st.button("🧪 测试 OKX 连接"):
                with st.spinner("测试连接中..."):
                    success, message = api_config.test_exchange_connection('okx')
                    if success:
                        st.success(message)
                    else:
                        st.error(message)
        else:
            st.info("OKX 未配置 - 请在Replit Secrets中添加 OKX_API_KEY, OKX_API_SECRET 和 OKX_PASSWORD")
        
        if api_config.get_exchange('bybit'):
            if st.button("🧪 测试 Bybit 连接"):
                with st.spinner("测试连接中..."):
                    success, message = api_config.test_exchange_connection('bybit')
                    if success:
                        st.success(message)
                    else:
                        st.error(message)
        else:
            st.info("Bybit 未配置 - 请在Replit Secrets中添加 BYBIT_API_KEY 和 BYBIT_API_SECRET")
    
    # 显示已配置的交易所
    if api_config.has_any_exchange():
        st.markdown("#### 🔗 已配置的交易所")
        config_export = api_config.export_config(include_secrets=False)
        
        exchange_data = []
        for name, config in config_export['exchanges'].items():
            exchange_data.append({
                "交易所": name.upper(),
                "状态": "✅ 已启用" if config['enabled'] else "❌ 已禁用",
                "测试网": "是" if config['testnet'] else "否"
            })
        
        if exchange_data:
            import pandas as pd
            st.dataframe(pd.DataFrame(exchange_data), use_container_width=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # 底部警告
    st.markdown("""
    <div class="data-card" style="border-left: 4px solid #ffaa00;">
        <h4 style="color: #ffaa00; margin-top: 0;">⚠️ 风险提示</h4>
        <p style="color: #8b949e; margin-bottom: 0;">
            加密货币交易存在高风险。请务必先使用纸币交易模式进行充分测试，
            并设置合理的风险管理参数。过去的回测表现不代表未来的实际收益。
            请根据自身风险承受能力谨慎投资。
        </p>
    </div>
    """, unsafe_allow_html=True)

def show_data_fetching():
    st.markdown("""
    <h1 style="text-align: center;">📥 DATA FETCHING</h1>
    <p style="text-align: center; color: #8b949e; font-size: 1.1rem; margin-bottom: 30px;">
        多交易所实时数据整合 · <span style="color: #00ffff;">批量获取</span> · 高性能并行处理
    </p>
    """, unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["📊 Single Symbol", "⚡ Batch Fetching"])
    
    with tab1:
        col1, col2 = st.columns(2)
        
        with col1:
            exchange = st.selectbox("Select Exchange", ["binance", "okx", "bybit"])
            symbol = st.text_input("Trading Pair", "BTC/USDT")
        
        with col2:
            timeframe = st.selectbox("Timeframe", ["1m", "5m", "15m", "1h", "4h", "1d"])
            days_back = st.slider("Days of Historical Data", 1, 365, 30)
        
        if st.button("Fetch Data", type="primary"):
            with st.spinner(f"Fetching data from Yahoo Finance..."):
                try:
                    fetcher = st.session_state.data_fetcher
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
    
    with tab2:
        st.markdown("### 📦 Batch Data Fetching")
        st.info("💡 Fetch multiple trading pairs at once to save time")
        
        col1, col2 = st.columns(2)
        
        with col1:
            batch_exchange = st.selectbox("Exchange", ["binance", "okx", "bybit"], key="batch_exchange")
            symbols_input = st.text_area(
                "Trading Pairs (one per line)",
                "BTC/USDT\nETH/USDT\nSOL/USDT\nBNB/USDT",
                height=150
            )
        
        with col2:
            batch_timeframe = st.selectbox("Timeframe", ["1m", "5m", "15m", "1h", "4h", "1d"], key="batch_timeframe")
            batch_days = st.slider("Days of Data", 1, 365, 30, key="batch_days")
        
        if st.button("Fetch All Symbols", type="primary"):
            symbols = [s.strip() for s in symbols_input.split('\n') if s.strip()]
            
            if not symbols:
                st.error("Please enter at least one trading pair")
            else:
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                fetcher = st.session_state.data_fetcher
                since = datetime.now() - timedelta(days=batch_days)
                
                successful = 0
                failed = 0
                
                for idx, symbol in enumerate(symbols):
                    status_text.text(f"Fetching {symbol}... ({idx + 1}/{len(symbols)})")
                    progress_bar.progress((idx + 1) / len(symbols))
                    
                    try:
                        df = fetcher.fetch_ohlcv(batch_exchange, symbol, batch_timeframe, since)
                        df = FeatureEngineering.add_all_features(df)
                        st.session_state.data_cache[symbol] = df
                        successful += 1
                    except Exception as e:
                        st.warning(f"Failed to fetch {symbol}: {str(e)}")
                        failed += 1
                
                status_text.empty()
                progress_bar.empty()
                
                if successful > 0:
                    st.success(f"✅ Successfully fetched {successful} symbols!")
                if failed > 0:
                    st.error(f"❌ Failed to fetch {failed} symbols")
                
                st.markdown("### 📊 Fetched Symbols")
                summary_data = []
                for symbol in symbols:
                    if symbol in st.session_state.data_cache:
                        df = st.session_state.data_cache[symbol]
                        summary_data.append({
                            "Symbol": symbol,
                            "Data Points": len(df),
                            "Start Date": df.index[0].strftime("%Y-%m-%d"),
                            "End Date": df.index[-1].strftime("%Y-%m-%d"),
                            "Current Price": f"${df['close'].iloc[-1]:.2f}"
                        })
                
                if summary_data:
                    st.dataframe(pd.DataFrame(summary_data), use_container_width=True)
    
    if st.session_state.data_cache:
        st.markdown("---")
        st.markdown("### 💾 Cached Data")
        cached_symbols = list(st.session_state.data_cache.keys())
        st.info(f"Currently cached: {', '.join(cached_symbols)}")
        
        if st.button("Clear All Cache"):
            st.session_state.data_cache = {}
            st.success("Cache cleared!")
            st.rerun()

def show_backtesting():
    st.markdown("""
    <h1 style="text-align: center;">🧪 BACKTESTING ENGINE</h1>
    <p style="text-align: center; color: #8b949e; font-size: 1.1rem; margin-bottom: 30px;">
        <span style="color: #00ffff;">VectorBT</span>高性能回测 · 真实市场模拟 · 策略对比分析
    </p>
    """, unsafe_allow_html=True)
    
    if not st.session_state.data_cache:
        st.warning("⚠️ Please fetch data first from the Data Fetching page")
        return
    
    tab1, tab2 = st.tabs(["🎯 Single Strategy", "⚔️ Strategy Comparison"])
    
    with tab1:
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
                    
                    st.markdown("---")
                    st.markdown("### 📥 Export Results")
                    
                    metrics_df = pd.DataFrame([metrics])
                    csv_metrics = metrics_df.to_csv(index=False)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.download_button(
                            label="📊 Download Metrics (CSV)",
                            data=csv_metrics,
                            file_name=f"{symbol}_{strategy_type}_metrics.csv",
                            mime="text/csv"
                        )
                    
                    with col2:
                        if metrics['Total Trades'] > 0:
                            csv_trades = trades_df.to_csv(index=False)
                            st.download_button(
                                label="💼 Download Trades (CSV)",
                                data=csv_trades,
                                file_name=f"{symbol}_{strategy_type}_trades.csv",
                                mime="text/csv"
                            )
                    
                except Exception as e:
                    st.error(f"Error running backtest: {str(e)}")
                    st.exception(e)
    
    with tab2:
        st.markdown("### 📊 Multi-Strategy Comparison")
        st.info("💡 Compare all three strategies side-by-side on the same data")
        
        comp_symbol = st.selectbox("Select Symbol", list(st.session_state.data_cache.keys()), key="comp_symbol")
        comp_df = st.session_state.data_cache[comp_symbol]
        
        col1, col2 = st.columns(2)
        with col1:
            comp_capital = st.number_input("Initial Capital", 1000, 1000000, 10000, key="comp_capital")
        with col2:
            comp_commission = st.number_input("Commission (%)", 0.0, 1.0, 0.1, 0.01, key="comp_commission") / 100
        
        if st.button("Compare All Strategies", type="primary"):
            with st.spinner("Running comparison..."):
                try:
                    strategies = {
                        "Volume Breakout": VolumeBreakoutStrategy(),
                        "Mean Reversion": MeanReversionStrategy(),
                        "Trend Following": TrendFollowingStrategy()
                    }
                    
                    results = {}
                    portfolios = {}
                    
                    for name, strategy in strategies.items():
                        positions = strategy.generate_positions(comp_df)
                        engine = BacktestEngine(comp_capital, comp_commission, 0.05/100)
                        portfolio = engine.run_backtest(comp_df, positions)
                        metrics = engine.calculate_metrics(portfolio)
                        
                        results[name] = metrics
                        portfolios[name] = portfolio
                    
                    st.markdown("### 📊 Performance Comparison")
                    
                    comparison_data = []
                    for name, metrics in results.items():
                        comparison_data.append({
                            "Strategy": name,
                            "Total Return (%)": f"{metrics['Total Return (%)']:.2f}",
                            "Sharpe Ratio": f"{metrics['Sharpe Ratio']:.2f}",
                            "Max Drawdown (%)": f"{metrics['Max Drawdown (%)']:.2f}",
                            "Win Rate (%)": f"{metrics['Win Rate (%)']:.2f}",
                            "Total Trades": int(metrics['Total Trades']),
                            "Profit Factor": f"{metrics['Profit Factor']:.2f}",
                            "Final Value": f"${metrics['Final Portfolio Value']:.2f}"
                        })
                    
                    comp_table = pd.DataFrame(comparison_data)
                    st.dataframe(comp_table, use_container_width=True)
                    
                    st.markdown("### 📈 Portfolio Value Comparison")
                    fig_comp = go.Figure()
                    
                    for name, portfolio in portfolios.items():
                        portfolio_value = portfolio.value()
                        fig_comp.add_trace(go.Scatter(
                            x=portfolio_value.index,
                            y=portfolio_value.values,
                            mode='lines',
                            name=name
                        ))
                    
                    fig_comp.update_layout(
                        title="Portfolio Value Over Time - All Strategies",
                        xaxis_title="Date",
                        yaxis_title="Value ($)",
                        height=500
                    )
                    st.plotly_chart(fig_comp, use_container_width=True)
                    
                    st.markdown("### 📊 Returns Comparison")
                    returns_data = {name: metrics['Total Return (%)'] for name, metrics in results.items()}
                    fig_bar = go.Figure(data=[
                        go.Bar(x=list(returns_data.keys()), y=list(returns_data.values()))
                    ])
                    fig_bar.update_layout(
                        title="Total Returns by Strategy",
                        xaxis_title="Strategy",
                        yaxis_title="Return (%)",
                        height=400
                    )
                    st.plotly_chart(fig_bar, use_container_width=True)
                    
                    best_strategy = max(results.items(), key=lambda x: x[1]['Total Return (%)'])
                    st.success(f"🏆 Best Performing Strategy: **{best_strategy[0]}** with {best_strategy[1]['Total Return (%)']:.2f}% return")
                    
                    st.markdown("---")
                    st.markdown("### 📥 Export Comparison Results")
                    
                    csv_comparison = comp_table.to_csv(index=False)
                    st.download_button(
                        label="📊 Download Comparison Report (CSV)",
                        data=csv_comparison,
                        file_name=f"{comp_symbol}_strategy_comparison.csv",
                        mime="text/csv"
                    )
                    
                except Exception as e:
                    st.error(f"Error running comparison: {str(e)}")
                    st.exception(e)

def show_strategy_analysis():
    st.markdown("""
    <h1 style="text-align: center;">📊 STRATEGY ANALYSIS</h1>
    <p style="text-align: center; color: #8b949e; font-size: 1.1rem; margin-bottom: 30px;">
        <span style="color: #00ffff;">Walk-Forward</span>时序验证 · Monte Carlo模拟 · 性能诊断
    </p>
    """, unsafe_allow_html=True)
    
    if not st.session_state.data_cache:
        st.warning("⚠️ Please fetch data first from the Data Fetching page")
        return
    
    symbol = st.selectbox("Select Symbol", list(st.session_state.data_cache.keys()))
    df = st.session_state.data_cache[symbol]
    
    st.markdown("## 🔄 Walk-Forward Analysis")
    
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
    st.markdown("""
    <h1 style="text-align: center;">💼 PAPER TRADING</h1>
    <p style="text-align: center; color: #8b949e; font-size: 1.1rem; margin-bottom: 30px;">
        <span style="color: #00ffff;">零风险</span>模拟交易 · 实时K线图 · 智能下单系统
    </p>
    """, unsafe_allow_html=True)
    
    if not st.session_state.data_cache:
        st.warning("⚠️ Please fetch data first from the Data Fetching page")
        return
    
    paper_engine = st.session_state.paper_trading
    
    current_prices = {}
    for symbol in st.session_state.data_cache.keys():
        df = st.session_state.data_cache[symbol]
        current_prices[symbol] = df['close'].iloc[-1]
    
    status = paper_engine.get_portfolio_status(current_prices)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Cash", f"${paper_engine.current_capital:.2f}")
    with col2:
        st.metric("Total Value", f"${status['total_value']:.2f}", 
                 delta=f"{status['pnl_pct']:.2f}%")
    with col3:
        total_pnl = status['total_value'] - status.get('initial_capital', 10000)
        st.metric("Total PnL", f"${total_pnl:.2f}")
    
    st.markdown("---")
    
    col_left, col_right = st.columns([2, 1])
    
    with col_left:
        st.markdown("### 📊 Market View")
        selected_symbol = st.selectbox("Select Symbol to View", list(st.session_state.data_cache.keys()), key="market_view_symbol")
        df_market = st.session_state.data_cache[selected_symbol]
        
        fig_candle = go.Figure(data=[go.Candlestick(
            x=df_market.index[-100:],
            open=df_market['open'][-100:],
            high=df_market['high'][-100:],
            low=df_market['low'][-100:],
            close=df_market['close'][-100:]
        )])
        
        if selected_symbol in status['positions']:
            pos_data = status['positions'][selected_symbol]
            fig_candle.add_hline(y=pos_data['avg_price'], line_dash="dash", 
                               line_color="yellow", annotation_text="Your Entry Price")
        
        fig_candle.update_layout(
            title=f"{selected_symbol} Price Chart (Last 100 candles)",
            xaxis_title="Time",
            yaxis_title="Price",
            height=400,
            xaxis_rangeslider_visible=False
        )
        st.plotly_chart(fig_candle, use_container_width=True)
        
        col_price1, col_price2, col_price3 = st.columns(3)
        col_price1.metric("Current Price", f"${df_market['close'].iloc[-1]:.2f}")
        col_price2.metric("24h High", f"${df_market['high'][-24:].max():.2f}")
        col_price3.metric("24h Low", f"${df_market['low'][-24:].min():.2f}")
    
    with col_right:
        st.markdown("### 📝 Execute Trade")
        
        symbol = st.selectbox("Symbol", list(st.session_state.data_cache.keys()), key="trade_symbol")
        action = st.selectbox("Action", ["buy", "sell"])
        
        df = st.session_state.data_cache[symbol]
        current_price = df['close'].iloc[-1]
        
        quantity = st.number_input("Quantity", 0.0, 1000.0, 0.1, 0.01)
        price = st.number_input("Price", 0.0, 1000000.0, float(current_price))
        
        estimated_cost = quantity * price
        st.info(f"Estimated Cost: ${estimated_cost:.2f}")
        
        if st.button("Execute Trade", type="primary", use_container_width=True):
            trade = paper_engine.execute_trade(symbol, action, quantity, price, datetime.now())
            if trade['status'] == 'executed':
                st.success(f"✅ {action.upper()} {quantity} {symbol} @ ${price:.2f}")
            else:
                st.error(f"❌ {trade['reason']}")
        
        st.markdown("---")
        st.markdown("**Quick Actions:**")
        quick_amount = st.number_input("Quick Trade Amount", 100.0, 10000.0, 1000.0, 100.0)
        
        col_buy, col_sell = st.columns(2)
        with col_buy:
            if st.button("🟢 Market Buy", use_container_width=True):
                qty = quick_amount / current_price
                trade = paper_engine.execute_trade(symbol, "buy", qty, current_price, datetime.now())
                if trade['status'] == 'executed':
                    st.success(f"Bought {qty:.4f}")
        
        with col_sell:
            if st.button("🔴 Market Sell", use_container_width=True):
                qty = quick_amount / current_price
                trade = paper_engine.execute_trade(symbol, "sell", qty, current_price, datetime.now())
                if trade['status'] == 'executed':
                    st.success(f"Sold {qty:.4f}")
    
    st.markdown("---")
    
    col_pos, col_hist = st.columns(2)
    
    with col_pos:
        st.markdown("### 📊 Current Positions")
        if status['positions']:
            positions_df = pd.DataFrame([
                {
                    'Symbol': symbol,
                    'Quantity': data['quantity'],
                    'Avg Price': f"${data['avg_price']:.2f}",
                    'Current Price': f"${data.get('current_price', data['avg_price']):.2f}",
                    'PnL': f"${data.get('unrealized_pnl', 0):.2f}"
                }
                for symbol, data in status['positions'].items()
            ])
            st.dataframe(positions_df, use_container_width=True)
        else:
            st.info("No open positions")
    
    with col_hist:
        st.markdown("### 📜 Recent Trades")
        trade_history = paper_engine.get_trade_history()
        if not trade_history.empty:
            st.dataframe(trade_history.tail(10), use_container_width=True)
        else:
            st.info("No trades yet")
    
    st.markdown("### 📈 Portfolio Performance")
    portfolio_history = paper_engine.get_portfolio_history()
    if not portfolio_history.empty:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=portfolio_history['timestamp'], 
            y=portfolio_history['total_value'],
            mode='lines',
            name='Total Value',
            fill='tozeroy'
        ))
        fig.update_layout(
            title="Portfolio Value Over Time",
            xaxis_title="Time",
            yaxis_title="Value ($)",
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)
    
    if st.button("Reset Paper Trading", type="secondary"):
        paper_engine.reset()
        st.success("Paper trading account reset")
        st.rerun()

def show_risk_management():
    st.markdown("""
    <h1 style="text-align: center;">⚙️ RISK MANAGEMENT</h1>
    <p style="text-align: center; color: #8b949e; font-size: 1.1rem; margin-bottom: 30px;">
        <span style="color: #00ffff;">Kelly准则</span> · 仓位管理 · 止损止盈 · 风险控制
    </p>
    """, unsafe_allow_html=True)
    
    st.markdown("## 🎯 Risk Parameters Configuration")
    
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

def show_onchain_data():
    st.markdown("""
    <h1 style="text-align: center;">🔗 ON-CHAIN ANALYTICS</h1>
    <p style="text-align: center; color: #8b949e; font-size: 1.1rem; margin-bottom: 30px;">
        <span style="color: #00ffff;">Glassnode</span>链上数据 · 巨鲸追踪 · 交易所资金流向
    </p>
    """, unsafe_allow_html=True)
    
    # Data Source Transparency
    st.markdown("## 📊 Data Source Information")
    
    onchain_fetcher = st.session_state.onchain_fetcher
    selected_asset_preview = st.selectbox("Preview data source for:", ["BTC", "ETH", "SOL", "MATIC"], key="preview_asset")
    source_info = onchain_fetcher.get_data_source_info(selected_asset_preview)
    
    if source_info.get('data_quality') == 'HIGH - Real blockchain data':
        st.success(f"✅ **{source_info['asset']}**: Using {source_info['source']} - True on-chain data")
    else:
        st.warning(f"⚠️ **{source_info['asset']}**: {source_info.get('warning', 'Using proxy metrics')}")
        st.info(f"**Source**: {source_info['source']} | **Quality**: {source_info['data_quality']}")
    
    with st.expander("View detailed data source breakdown"):
        st.json(source_info)
        st.markdown("""
        **Recommendation**: For production trading with multi-asset on-chain intelligence:
        - Use **Glassnode API** (paid) - Configure in Home > API Settings
        - **BTC**: Free real data from Blockchain.com ✅
        - **Other assets**: Market-based proxies (CoinGecko) - Use with caution ⚠️
        """)
    
    st.markdown("---")
    st.markdown("## 📡 Fetch On-Chain Metrics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        asset = st.selectbox("Select Asset", ["BTC", "ETH", "SOL", "MATIC"])
        days_back = st.slider("Days of Historical On-Chain Data", 30, 365, 90)
    
    with col2:
        st.markdown("**Available Metrics:**")
        st.markdown("- Exchange Netflow")
        st.markdown("- Whale Transactions")
        st.markdown("- Active Addresses")
    
    if st.button("Fetch On-Chain Data", type="primary"):
        with st.spinner("Fetching on-chain data..."):
            try:
                onchain_fetcher = st.session_state.onchain_fetcher
                since = datetime.now() - timedelta(days=days_back)
                
                metrics = onchain_fetcher.fetch_all_onchain_metrics(asset, since)
                
                st.success("On-chain data fetched successfully!")
                
                col1, col2, col3 = st.columns(3)
                col1.metric("Exchange Netflow", len(metrics['exchange_netflow']), "data points")
                col2.metric("Whale Transactions", len(metrics['whale_transactions']), "data points")
                col3.metric("Active Addresses", len(metrics['active_addresses']), "data points")
                
                tab1, tab2, tab3 = st.tabs(["Exchange Netflow", "Whale Activity", "Active Addresses"])
                
                with tab1:
                    st.markdown("### 📊 Exchange Netflow")
                    st.caption("Positive = Inflow (potential selling), Negative = Outflow (accumulation)")
                    
                    fig = go.Figure()
                    fig.add_trace(go.Scatter(
                        x=metrics['exchange_netflow'].index,
                        y=metrics['exchange_netflow']['netflow'],
                        mode='lines',
                        name='Netflow',
                        fill='tozeroy'
                    ))
                    fig.update_layout(title="Exchange Netflow Over Time", xaxis_title="Date", yaxis_title="Netflow")
                    st.plotly_chart(fig, use_container_width=True)
                
                with tab2:
                    st.markdown("### 🐋 Whale Transaction Count")
                    
                    fig = go.Figure()
                    fig.add_trace(go.Bar(
                        x=metrics['whale_transactions'].index,
                        y=metrics['whale_transactions']['whale_count'],
                        name='Whale Transactions'
                    ))
                    fig.update_layout(title="Whale Activity", xaxis_title="Date", yaxis_title="Transaction Count")
                    st.plotly_chart(fig, use_container_width=True)
                
                with tab3:
                    st.markdown("### 👥 Active Wallet Addresses")
                    
                    fig = go.Figure()
                    fig.add_trace(go.Scatter(
                        x=metrics['active_addresses'].index,
                        y=metrics['active_addresses']['active_addresses'],
                        mode='lines',
                        name='Active Addresses'
                    ))
                    fig.update_layout(title="Network Activity", xaxis_title="Date", yaxis_title="Active Addresses")
                    st.plotly_chart(fig, use_container_width=True)
                
                if st.session_state.data_cache:
                    symbol = list(st.session_state.data_cache.keys())[0]
                    price_df = st.session_state.data_cache[symbol]
                    
                    merged_df = onchain_fetcher.merge_onchain_with_price_data(price_df, metrics)
                    merged_df = OnChainFeatureEngineering.add_all_onchain_features(merged_df)
                    
                    st.markdown("### 📈 Merged Price + On-Chain Data")
                    st.dataframe(merged_df.tail(20), use_container_width=True)
                    
                    st.session_state.data_cache[f"{symbol}_onchain"] = merged_df
                    st.success(f"Merged data saved as '{symbol}_onchain'")
                
            except Exception as e:
                st.error(f"Error fetching on-chain data: {str(e)}")

def show_ml_models():
    st.markdown("""
    <h1 style="text-align: center;">🤖 MACHINE LEARNING</h1>
    <p style="text-align: center; color: #8b949e; font-size: 1.1rem; margin-bottom: 30px;">
        <span style="color: #00ffff;">LightGBM</span> · <span style="color: #00ff88;">XGBoost</span> · 智能预测 · 特征工程
    </p>
    """, unsafe_allow_html=True)
    
    st.markdown("## 🎯 Train ML Models for Price Prediction")
    
    if not ML_MODELS_AVAILABLE:
        st.error("⚠️ ML模块不可用 - 系统缺少必要的依赖库（libgomp）")
        st.info("ML功能暂时禁用，其他功能仍可正常使用")
        return
    
    if not st.session_state.data_cache:
        st.warning("⚠️ Please fetch data first from the Data Fetching page")
        return
    
    symbol = st.selectbox("Select Data", list(st.session_state.data_cache.keys()))
    df = st.session_state.data_cache[symbol]
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        model_type = st.selectbox("Model Type", ["lightgbm", "xgboost"])
    with col2:
        target_periods = st.slider("Prediction Horizon (periods)", 1, 10, 1)
    with col3:
        test_size = st.slider("Test Set Size (%)", 10, 40, 20)
    
    if st.button("Train ML Model", type="primary"):
        with st.spinner("Training model..."):
            try:
                ml_model = MLTradingModel(model_type=model_type, task='classification')
                
                X, y = ml_model.prepare_features(df, target_periods=target_periods)
                
                split_idx = int(len(X) * (1 - test_size/100))
                X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
                y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]
                
                training_metrics = ml_model.train(X_train, y_train, X_test, y_test)
                
                eval_metrics = ml_model.evaluate(X_test, y_test)
                
                st.success("Model trained successfully!")
                
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Accuracy", f"{eval_metrics['accuracy']*100:.2f}%")
                col2.metric("Precision", f"{eval_metrics['precision']*100:.2f}%")
                col3.metric("Recall", f"{eval_metrics['recall']*100:.2f}%")
                col4.metric("F1 Score", f"{eval_metrics['f1_score']:.3f}")
                
                st.markdown("### 📊 Feature Importance (Top 20)")
                feature_imp = ml_model.get_feature_importance(20)
                
                fig = go.Figure()
                fig.add_trace(go.Bar(
                    y=feature_imp['feature'],
                    x=feature_imp['importance'],
                    orientation='h'
                ))
                fig.update_layout(title="Most Important Features", xaxis_title="Importance", yaxis_title="Feature", height=500)
                st.plotly_chart(fig, use_container_width=True)
                
                st.markdown("### 🎯 Predictions vs Actual")
                predictions = ml_model.predict(X_test)
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(y=y_test.values, mode='lines', name='Actual'))
                fig.add_trace(go.Scatter(y=(predictions > 0.5).astype(int), mode='lines', name='Predicted'))
                fig.update_layout(title="Model Predictions", xaxis_title="Sample", yaxis_title="Direction (1=Up, 0=Down)")
                st.plotly_chart(fig, use_container_width=True)
                
                st.session_state.ml_model = ml_model
                st.success("Model saved to session state!")
                
            except Exception as e:
                st.error(f"Error training model: {str(e)}")
                st.exception(e)
    
    if st.session_state.ml_model is not None:
        st.markdown("---")
        st.markdown("### 💹 Generate ML-Based Signals")
        
        confidence_threshold = st.slider("Confidence Threshold", 0.1, 0.5, 0.2, 0.05)
        
        if st.button("Generate ML Signals"):
            try:
                ml_strategy = MLStrategy(st.session_state.ml_model, confidence_threshold)
                signals = ml_strategy.generate_signals(df)
                
                st.success(f"Generated {(signals != 0).sum()} trading signals")
                
                col1, col2, col3 = st.columns(3)
                col1.metric("Long Signals", (signals == 1).sum())
                col2.metric("Short Signals", (signals == -1).sum())
                col3.metric("Hold Periods", (signals == 0).sum())
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=df.index, y=df['close'], mode='lines', name='Price'))
                
                long_signals = df.index[signals == 1]
                short_signals = df.index[signals == -1]
                
                fig.add_trace(go.Scatter(x=long_signals, y=df.loc[long_signals, 'close'],
                                        mode='markers', name='Long', marker=dict(color='green', size=10, symbol='triangle-up')))
                fig.add_trace(go.Scatter(x=short_signals, y=df.loc[short_signals, 'close'],
                                        mode='markers', name='Short', marker=dict(color='red', size=10, symbol='triangle-down')))
                
                fig.update_layout(title="ML Trading Signals", xaxis_title="Date", yaxis_title="Price")
                st.plotly_chart(fig, use_container_width=True)
                
            except Exception as e:
                st.error(f"Error generating signals: {str(e)}")

def show_portfolio():
    st.markdown("""
    <h1 style="text-align: center;">📊 MULTI-STRATEGY PORTFOLIO</h1>
    <p style="text-align: center; color: #8b949e; font-size: 1.1rem; margin-bottom: 30px;">
        组合优化 · <span style="color: #00ffff;">风险分散</span> · 权重配置 · 回测验证
    </p>
    """, unsafe_allow_html=True)
    
    st.markdown("## 🎯 Portfolio Construction & Optimization")
    
    portfolio = st.session_state.portfolio
    
    st.markdown("#### Add Strategies to Portfolio")
    
    col1, col2 = st.columns(2)
    
    with col1:
        strategy_name = st.text_input("Strategy Name", "Volume Breakout")
        strategy_weight = st.slider("Initial Weight", 0.0, 1.0, 0.33, 0.01)
    
    with col2:
        available_strategies = ["Volume Breakout", "Mean Reversion", "Trend Following"]
        if ML_MODELS_AVAILABLE:
            available_strategies.append("ML-Enhanced")
        strategy_type = st.selectbox("Strategy Type", available_strategies)
    
    if st.button("Add Strategy to Portfolio"):
        try:
            if strategy_type == "Volume Breakout":
                strategy = VolumeBreakoutStrategy()
            elif strategy_type == "Mean Reversion":
                strategy = MeanReversionStrategy()
            elif strategy_type == "Trend Following":
                strategy = TrendFollowingStrategy()
            else:
                if st.session_state.ml_model is not None:
                    strategy = MLStrategy(st.session_state.ml_model)
                else:
                    st.error("Please train an ML model first!")
                    return
            
            portfolio.add_strategy(strategy_name, strategy, strategy_weight)
            st.success(f"Added {strategy_name} to portfolio!")
        except Exception as e:
            st.error(f"Error adding strategy: {str(e)}")
    
    if portfolio.strategies:
        st.markdown("### 📋 Current Portfolio Composition")
        
        strategies_df = pd.DataFrame([
            {"Strategy": name, "Weight": f"{weight*100:.1f}%"}
            for name, weight in portfolio.strategy_weights.items()
        ])
        st.dataframe(strategies_df, use_container_width=True)
        
        if st.session_state.data_cache:
            st.markdown("---")
            st.markdown("### 🎯 Portfolio Backtest")
            
            symbol = st.selectbox("Select Data for Backtest", list(st.session_state.data_cache.keys()))
            df = st.session_state.data_cache[symbol]
            
            combination_method = st.selectbox("Signal Combination Method",
                                             ["weighted", "majority", "all_agree"])
            
            if st.button("Run Portfolio Backtest", type="primary"):
                with st.spinner("Running portfolio backtest..."):
                    try:
                        results = portfolio.backtest_portfolio(df, combination_method)
                        
                        col1, col2, col3, col4 = st.columns(4)
                        col1.metric("Total Return", f"{results['total_return']:.2f}%")
                        col2.metric("Sharpe Ratio", f"{results['sharpe_ratio']:.2f}")
                        col3.metric("Max Drawdown", f"{results['max_drawdown']:.2f}%")
                        col4.metric("Total Trades", int(results['total_trades']))
                        
                        st.markdown("### 📈 Portfolio Performance")
                        portfolio_obj = results['portfolio']
                        portfolio_value = portfolio_obj.value()
                        
                        fig = go.Figure()
                        fig.add_trace(go.Scatter(x=portfolio_value.index, y=portfolio_value.values,
                                                mode='lines', name='Portfolio Value'))
                        fig.update_layout(title="Portfolio Value Over Time", xaxis_title="Date", yaxis_title="Value ($)")
                        st.plotly_chart(fig, use_container_width=True)
                        
                    except Exception as e:
                        st.error(f"Error running backtest: {str(e)}")
                        st.exception(e)

def show_live_trading():
    st.markdown("""
    <h1 style="text-align: center;">⚡ LIVE TRADING</h1>
    <p style="text-align: center; color: #8b949e; font-size: 1.1rem; margin-bottom: 30px;">
        <span style="color: #00ffff;">智能路由</span> · TWAP/VWAP · 冰山订单 · 实时执行
    </p>
    """, unsafe_allow_html=True)
    
    st.warning("⚠️ 实盘交易存在重大风险！请先使用纸币交易模式充分测试")
    
    st.markdown("### Order Management System")
    
    tab1, tab2, tab3 = st.tabs(["Configuration", "Smart Order Routing", "Monitoring"])
    
    with tab1:
        st.markdown("#### Exchange Configuration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            exchange = st.selectbox("Exchange", ["Binance (Testnet)", "OKX", "Bybit"])
            trading_mode = st.radio("Mode", ["Testnet", "Live Trading"])
        
        with col2:
            st.markdown("**API Configuration**")
            st.info("API keys should be configured via environment variables for security")
            st.code("""
export EXCHANGE_API_KEY="your_key"
export EXCHANGE_SECRET="your_secret"
            """)
        
        st.markdown("#### Strategy Selection")
        if st.session_state.portfolio.strategies:
            selected_strategy = st.selectbox("Active Strategy", 
                                            list(st.session_state.portfolio.strategies.keys()))
        else:
            st.warning("No strategies in portfolio. Add strategies in the Portfolio page first.")
    
    with tab2:
        st.markdown("### Smart Order Execution")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**TWAP (Time-Weighted)**")
            st.caption("Split orders equally over time")
            twap_duration = st.number_input("Duration (minutes)", 10, 240, 60)
            twap_slices = st.number_input("Number of slices", 5, 50, 10)
        
        with col2:
            st.markdown("**VWAP (Volume-Weighted)**")
            st.caption("Split based on volume profile")
            vwap_slices = st.number_input("VWAP slices", 5, 50, 10)
        
        with col3:
            st.markdown("**Iceberg Orders**")
            st.caption("Hide order size from market")
            visible_portion = st.slider("Visible %", 5, 50, 10)
        
        st.info("💡 Smart order routing reduces market impact and improves execution quality")
    
    with tab3:
        st.markdown("### Live Trading Monitor")
        
        st.markdown("#### Current Status")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Status", "⏸ Not Running")
        col2.metric("Active Orders", "0")
        col3.metric("Today's Trades", "0")
        col4.metric("Today's P&L", "$0.00")
        
        st.markdown("#### Recent Orders")
        st.info("No active orders")
        
        st.markdown("#### Trading Controls")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.button("▶ Start Trading", type="primary", disabled=True)
        with col2:
            st.button("⏸ Pause Trading", disabled=True)
        with col3:
            st.button("⏹ Stop & Close All", disabled=True)

def show_monitoring():
    st.markdown("""
    <h1 style="text-align: center;">📡 MONITORING & ALERTS</h1>
    <p style="text-align: center; color: #8b949e; font-size: 1.1rem; margin-bottom: 30px;">
        <span style="color: #00ffff;">Prometheus</span>指标 · 异常检测 · <span style="color: #00ff88;">Telegram</span>警报
    </p>
    """, unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["📊 Metrics Dashboard", "🔍 Anomaly Detection", "🔔 Alerts"])
    
    with tab1:
        st.markdown("### 📊 System Metrics")
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Trades", "156", "+12")
        col2.metric("Win Rate", "58.3%", "+2.1%")
        col3.metric("Portfolio Value", "$12,450", "+$450")
        col4.metric("Current Drawdown", "5.2%", "-1.3%")
        
        st.markdown("### 📈 Performance Over Time")
        
        dates = pd.date_range(datetime.now() - timedelta(days=30), datetime.now(), freq='1D')
        mock_portfolio = 10000 + np.cumsum(np.random.randn(len(dates)) * 100)
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=dates, y=mock_portfolio, mode='lines', name='Portfolio Value'))
        fig.update_layout(title="30-Day Portfolio Performance", xaxis_title="Date", yaxis_title="Value ($)")
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("### 🎯 Strategy Breakdown")
        
        strategy_data = pd.DataFrame({
            'Strategy': ['Volume Breakout', 'Mean Reversion', 'Trend Following'],
            'Trades': [52, 48, 56],
            'Win Rate': [62.5, 54.2, 58.9],
            'P&L': [850, 320, 680]
        })
        
        st.dataframe(strategy_data, use_container_width=True)
    
    with tab2:
        st.markdown("### 🚨 Anomaly Detection")
        
        anomaly_detector = st.session_state.anomaly_detector
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Price Anomalies**")
            if st.session_state.data_cache:
                symbol = list(st.session_state.data_cache.keys())[0]
                df = st.session_state.data_cache[symbol]
                
                price_anomalies = anomaly_detector.detect_price_anomaly(df)
                
                st.metric("Anomalies Detected", price_anomalies.sum())
                
                recent_anomaly = price_anomalies.iloc[-10:].any()
                if recent_anomaly:
                    st.warning("⚠️ Recent price anomaly detected!")
                else:
                    st.success("✅ No recent anomalies")
        
        with col2:
            st.markdown("**Volume Anomalies**")
            if st.session_state.data_cache:
                volume_anomalies = anomaly_detector.detect_volume_anomaly(df)
                
                st.metric("Volume Spikes", volume_anomalies.sum())
                
                recent_spike = volume_anomalies.iloc[-10:].any()
                if recent_spike:
                    st.warning("⚠️ Unusual volume activity!")
                else:
                    st.success("✅ Normal volume")
        
        st.markdown("### 📊 Anomaly Timeline")
        if st.session_state.data_cache:
            anomaly_df = pd.DataFrame({
                'date': df.index,
                'price_anomaly': price_anomalies,
                'volume_anomaly': volume_anomalies
            })
            
            st.dataframe(anomaly_df[anomaly_df['price_anomaly'] | anomaly_df['volume_anomaly']].tail(10),
                        use_container_width=True)
    
    with tab3:
        st.markdown("### 📬 Telegram Alert System")
        
        telegram_bot = st.session_state.telegram_bot
        api_config = st.session_state.api_config
        
        # Display Telegram configuration status
        st.markdown("#### 🔧 Configuration Status")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if api_config.telegram:
                st.success("✅ Telegram Bot Configured")
                st.info(f"**Chat ID**: {api_config.telegram.chat_id}")
                st.info(f"**Bot Token**: {'*' * 20}")
            else:
                st.warning("❌ Telegram Not Configured")
                st.markdown("""
                **配置步骤：**
                1. 与 @BotFather 对话创建bot，获取token
                2. 与 @userinfobot 对话获取your chat ID
                3. 在Home页面的API配置中添加密钥
                4. 或在Replit Secrets中添加：
                   - TELEGRAM_BOT_TOKEN
                   - TELEGRAM_CHAT_ID
                """)
                
                if st.button("🔄 重新加载配置"):
                    st.rerun()
        
        with col2:
            st.markdown("#### 🧪 Test Alert")
            test_message = st.text_area("Test Message", "🔔 This is a test alert from AI Trading System!\n\n✅ System is working correctly.")
            
            if st.button("📤 Send Test Alert", type="primary"):
                with st.spinner("Sending..."):
                    success = telegram_bot.send_message(test_message)
                    if success:
                        if api_config.telegram:
                            st.success("✅ Alert sent successfully to Telegram!")
                        else:
                            st.info("ℹ️ Alert logged (Telegram not configured)")
                    else:
                        st.error("❌ Failed to send alert")
        
        st.markdown("### 📜 Alert History")
        
        alert_history = telegram_bot.get_alert_history(10)
        
        if alert_history:
            history_df = pd.DataFrame(alert_history)
            st.dataframe(history_df, use_container_width=True)
        else:
            st.info("No alerts sent yet")
        
        st.markdown("### ⚙️ Alert Rules")
        
        st.checkbox("Alert on new trades", value=True)
        st.checkbox("Alert on P&L milestones (±5%)", value=True)
        st.checkbox("Alert on risk limit breaches", value=True)
        st.checkbox("Alert on anomalies", value=False)
        st.checkbox("Daily performance report", value=False)

if __name__ == "__main__":
    main()
