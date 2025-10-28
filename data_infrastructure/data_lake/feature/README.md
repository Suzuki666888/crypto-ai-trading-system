# Feature Layer

## Purpose
Engineered features optimized for machine learning model training and inference. This layer bridges clean data and ML models.

## Feature Categories

### 1. Technical Indicators (20+ indicators)
- **Trend**: SMA, EMA, MACD, ADX, Parabolic SAR
- **Momentum**: RSI, Stochastic, Williams %R, ROC, MFI
- **Volatility**: Bollinger Bands, ATR, Keltner Channels
- **Volume**: OBV, Volume SMA, VWAP, A/D Line
- **Support/Resistance**: Ichimoku Cloud, Pivot Points

### 2. Market Microstructure
- **Order Flow**: Order flow imbalance, trade size distribution
- **Spread Metrics**: Bid-ask spread, effective spread, quoted spread
- **Depth**: Orderbook depth at various price levels
- **Liquidity**: Volume at best bid/ask, total orderbook volume
- **Pressure**: Buy/sell pressure ratio, aggressive order ratio

### 3. Statistical Features
- **Returns**: Simple, log, forward returns (1m, 5m, 15m, 1h, 4h, 1d)
- **Volatility**: Realized volatility, Parkinson, Garman-Klass
- **Autocorrelation**: Price and volume autocorrelation
- **Cointegration**: Cross-asset spread relationships
- **Distribution**: Skewness, kurtosis, quantiles

### 4. Time-based Features
- **Cyclical**: Hour, day of week, month (sin/cos encoded)
- **Session**: Asian/European/US market hours indicator
- **Calendar**: Is weekend, is month-end, is quarter-end
- **Relative Time**: Time since market open, time to close

### 5. Cross-asset Features
- **Correlation**: Rolling correlation with BTC, ETH
- **Beta**: Market beta relative to BTC
- **Dominance**: Asset's market cap / total market cap
- **Ratio**: ETH/BTC ratio, ALT/BTC ratios

### 6. On-chain Features
- **Network Activity**: Active addresses, transaction count
- **Exchange Flows**: Net inflow/outflow from exchanges
- **Holder Behavior**: Long-term holder balance changes
- **Whale Activity**: Large transaction count, whale accumulation

### 7. Sentiment Features
- **Funding Rates**: Perpetual futures funding
- **Open Interest**: Total open interest across exchanges
- **Liquidations**: Long/short liquidation volumes
- **Put/Call Ratio**: Options sentiment

## Directory Structure

```
feature/
├── v1/                           # Feature version
│   ├── technical_indicators/
│   │   ├── BTC-USDT/
│   │   │   └── 2025/10/
│   │   │       ├── indicators_daily.parquet
│   │   │       └── indicators_hourly.parquet
│   │   ├── ETH-USDT/
│   │   └── metadata/
│   │       ├── feature_definitions.yaml
│   │       └── statistics.json
│   ├── microstructure/
│   │   └── BTC-USDT/2025/10/*.parquet
│   ├── statistical/
│   │   └── BTC-USDT/2025/10/*.parquet
│   ├── time_features/
│   │   └── calendar_features.parquet
│   ├── cross_asset/
│   │   └── correlations/2025/10/*.parquet
│   └── onchain/
│       └── BTC/2025/10/*.parquet
├── v2/                           # New feature version (backward compatible)
│   └── ...
├── feature_registry.yaml         # Central feature catalog
└── feature_importance/           # Feature importance from models
    ├── lightgbm_v1_importance.json
    └── xgboost_v1_importance.json
```

## Feature Registry

Central catalog of all features with metadata:

```yaml
# feature_registry.yaml
features:
  - name: rsi_14
    version: v1
    type: technical_indicator
    category: momentum
    data_type: float64
    valid_range: [0, 100]
    calculation_window: 14_periods
    dependencies:
      - close_price
    description: "14-period Relative Strength Index"
    formula: "RSI = 100 - (100 / (1 + RS)), RS = avg_gain / avg_loss"
    owner: quant_team
    created_at: "2025-10-28"
    tags: [overbought, oversold, momentum]
    
  - name: orderbook_imbalance
    version: v1
    type: microstructure
    category: liquidity
    data_type: float64
    valid_range: [-1, 1]
    calculation_window: snapshot
    dependencies:
      - orderbook_snapshot
    description: "Order flow imbalance from top 10 levels"
    formula: "(bid_vol - ask_vol) / (bid_vol + ask_vol)"
    owner: ml_team
    created_at: "2025-10-28"
    tags: [orderbook, liquidity, imbalance]
    
  - name: btc_correlation_24h
    version: v1
    type: cross_asset
    category: correlation
    data_type: float64
    valid_range: [-1, 1]
    calculation_window: 24_hours
    dependencies:
      - symbol_returns
      - btc_returns
    description: "24-hour rolling correlation with BTC"
    formula: "pearson_correlation(returns, btc_returns, window=24h)"
    owner: quant_team
    created_at: "2025-10-28"
    tags: [correlation, btc, risk]
```

## Feature Schema

### Technical Indicators
```python
{
    "timestamp": 1698483600000,
    "symbol": "BTC-USDT",
    "timeframe": "5m",
    
    # Trend indicators
    "sma_20": Decimal("34567.89"),
    "ema_12": Decimal("34568.12"),
    "ema_26": Decimal("34565.43"),
    "macd": Decimal("2.69"),
    "macd_signal": Decimal("1.85"),
    "macd_histogram": Decimal("0.84"),
    "adx_14": 25.6,
    
    # Momentum
    "rsi_14": 62.3,
    "stoch_k": 75.4,
    "stoch_d": 72.1,
    "williams_r": -24.6,
    "roc_12": 0.023,
    "mfi_14": 58.7,
    
    # Volatility
    "bb_upper": Decimal("35000.00"),
    "bb_middle": Decimal("34567.89"),
    "bb_lower": Decimal("34135.78"),
    "bb_width": 0.025,
    "atr_14": Decimal("156.78"),
    "keltner_upper": Decimal("34890.12"),
    "keltner_middle": Decimal("34567.89"),
    "keltner_lower": Decimal("34245.66"),
    
    # Volume
    "obv": 123456789.0,
    "volume_sma_20": Decimal("1234.56"),
    "vwap": Decimal("34571.23"),
    
    # Ichimoku
    "ichimoku_conversion": Decimal("34590.00"),
    "ichimoku_base": Decimal("34550.00"),
    "ichimoku_span_a": Decimal("34570.00"),
    "ichimoku_span_b": Decimal("34530.00"),
    
    # Metadata
    "feature_version": "v1",
    "calculation_timestamp": "2025-10-28T08:10:00Z"
}
```

### Microstructure Features
```python
{
    "timestamp": 1698483600000,
    "symbol": "BTC-USDT",
    
    # Order flow
    "order_flow_imbalance": 0.15,      # Positive = buy pressure
    "aggressive_buy_ratio": 0.62,       # % of aggressive buys
    "trade_size_avg": Decimal("0.567"),
    "trade_size_median": Decimal("0.234"),
    "large_trade_count": 12,            # Trades > $100k
    
    # Spread
    "bid_ask_spread": Decimal("0.01"),
    "spread_bps": 0.29,                 # Basis points
    "effective_spread": Decimal("0.015"),
    "quoted_spread": Decimal("0.01"),
    
    # Depth
    "depth_bid_10": Decimal("456.78"),  # Total bid volume in top 10
    "depth_ask_10": Decimal("389.12"),
    "depth_ratio": 1.174,               # bid / ask
    "mid_price": Decimal("34567.895"),
    
    # Pressure
    "buy_pressure": 0.58,               # Buy volume / total volume
    "sell_pressure": 0.42,
    "pressure_ratio": 1.38,             # Buy / sell
    
    "feature_version": "v1"
}
```

### Statistical Features
```python
{
    "timestamp": 1698483600000,
    "symbol": "BTC-USDT",
    "timeframe": "5m",
    
    # Returns
    "return_1m": 0.0023,
    "return_5m": 0.0056,
    "return_15m": 0.0123,
    "return_1h": 0.0234,
    "log_return_1m": 0.0023,
    
    # Forward returns (for supervised learning)
    "forward_return_5m": 0.0034,
    "forward_return_15m": 0.0078,
    "forward_return_1h": 0.0156,
    
    # Volatility
    "realized_vol_24h": 0.045,
    "parkinson_vol": 0.038,
    "garman_klass_vol": 0.041,
    "vol_ratio": 1.18,                  # Current vol / historical avg
    
    # Autocorrelation
    "price_autocorr_lag1": 0.12,
    "volume_autocorr_lag1": 0.28,
    
    # Distribution
    "returns_skewness": -0.23,
    "returns_kurtosis": 3.45,
    "return_percentile_25": -0.0012,
    "return_percentile_75": 0.0015,
    
    "feature_version": "v1"
}
```

## Feature Engineering Pipeline

### Pipeline Stages
```python
# Pseudo-code
def feature_engineering_pipeline(clean_data, config):
    """
    1. Load clean data for time window
    2. Calculate base features
    3. Calculate derived features
    4. Add lagged features
    5. Validate feature distributions
    6. Save to feature layer
    """
    
    # 1. Load clean data (e.g., last 30 days for context)
    df = load_clean_data(symbol, start_date, end_date)
    
    # 2. Technical indicators (vectorized)
    df = add_technical_indicators(df)  # RSI, MACD, BB, etc.
    
    # 3. Microstructure features (from orderbook)
    df = add_microstructure_features(df, orderbook_data)
    
    # 4. Statistical features (rolling calculations)
    df = add_statistical_features(df, windows=[5, 15, 60, 240])
    
    # 5. Time features (cyclical encoding)
    df = add_time_features(df)
    
    # 6. Cross-asset features (requires multiple symbols)
    df = add_cross_asset_features(df, btc_data, eth_data)
    
    # 7. Lagged features (for temporal dependencies)
    df = add_lagged_features(df, lags=[1, 2, 3, 5, 10])
    
    # 8. Validate features
    validation_report = validate_features(df, feature_registry)
    
    # 9. Save
    save_features(df, output_path, version='v1')
    
    return validation_report
```

### Example: Technical Indicators
```python
def add_technical_indicators(df):
    """Add 20+ technical indicators"""
    import ta
    
    # Trend
    df['sma_20'] = df['close'].rolling(20).mean()
    df['ema_12'] = df['close'].ewm(span=12).mean()
    df['ema_26'] = df['close'].ewm(span=26).mean()
    df['macd'] = df['ema_12'] - df['ema_26']
    df['macd_signal'] = df['macd'].ewm(span=9).mean()
    df['macd_histogram'] = df['macd'] - df['macd_signal']
    
    # Momentum
    df['rsi_14'] = ta.momentum.RSIIndicator(df['close'], window=14).rsi()
    df['stoch_k'] = ta.momentum.StochasticOscillator(
        df['high'], df['low'], df['close'], window=14
    ).stoch()
    
    # Volatility
    bb = ta.volatility.BollingerBands(df['close'], window=20, window_dev=2)
    df['bb_upper'] = bb.bollinger_hband()
    df['bb_middle'] = bb.bollinger_mavg()
    df['bb_lower'] = bb.bollinger_lband()
    df['bb_width'] = (df['bb_upper'] - df['bb_lower']) / df['bb_middle']
    
    df['atr_14'] = ta.volatility.AverageTrueRange(
        df['high'], df['low'], df['close'], window=14
    ).average_true_range()
    
    # Volume
    df['obv'] = ta.volume.OnBalanceVolumeIndicator(
        df['close'], df['volume']
    ).on_balance_volume()
    
    df['vwap'] = (df['close'] * df['volume']).cumsum() / df['volume'].cumsum()
    
    return df
```

## Feature Validation

### Distribution Checks
```python
def validate_features(df, registry):
    """Validate feature distributions against expected ranges"""
    issues = []
    
    for feature_name, feature_def in registry.items():
        if feature_name not in df.columns:
            issues.append(f"Missing feature: {feature_name}")
            continue
        
        values = df[feature_name]
        valid_range = feature_def['valid_range']
        
        # Check range
        if values.min() < valid_range[0] or values.max() > valid_range[1]:
            issues.append(f"{feature_name} out of range: {values.min()} - {values.max()}")
        
        # Check nulls
        null_pct = values.isna().mean()
        if null_pct > 0.01:  # > 1% nulls
            issues.append(f"{feature_name} has {null_pct:.2%} nulls")
        
        # Check inf
        if np.isinf(values).any():
            issues.append(f"{feature_name} contains infinite values")
    
    return {
        'is_valid': len(issues) == 0,
        'issues': issues,
        'features_validated': len(registry),
        'timestamp': datetime.now().isoformat()
    }
```

### Feature Drift Detection
```python
def detect_feature_drift(current_features, historical_features):
    """Detect if feature distributions have drifted"""
    from scipy.stats import ks_2samp
    
    drift_report = {}
    
    for col in current_features.columns:
        if col in historical_features.columns:
            statistic, p_value = ks_2samp(
                current_features[col].dropna(),
                historical_features[col].dropna()
            )
            
            drift_report[col] = {
                'ks_statistic': statistic,
                'p_value': p_value,
                'has_drifted': p_value < 0.05  # Significant at 5% level
            }
    
    return drift_report
```

## Feature Store Integration

### Feature Serving
For low-latency production inference:

```python
# Redis for real-time feature serving
def get_latest_features(symbol, feature_names):
    """Get latest features from Redis cache"""
    import redis
    
    r = redis.Redis(host='localhost', port=6379)
    key = f"features:{symbol}:latest"
    
    features = r.hgetall(key)
    return {
        name: float(features.get(name, 0))
        for name in feature_names
    }

def update_features(symbol, features):
    """Update features in Redis"""
    r = redis.Redis(host='localhost', port=6379)
    key = f"features:{symbol}:latest"
    
    r.hmset(key, features)
    r.expire(key, 3600)  # 1 hour TTL
```

## Monitoring

### Feature Health Metrics
- **Coverage**: % of expected features present
- **Freshness**: Age of latest feature calculation
- **Quality**: % of features passing validation
- **Drift**: Number of features with detected drift

### Alerts
- Feature coverage < 95%
- Feature lag > 1 minute
- Validation failures > 1%
- Significant drift detected (p < 0.01)

## Operations

### Generate Features
```bash
python pipelines/transformation/feature_engineering.py \
    --input data_lake/clean/trades/BTC-USDT/2025/10/ \
    --output data_lake/feature/v1/technical_indicators/BTC-USDT/2025/10/ \
    --symbol BTC-USDT \
    --feature-groups technical,microstructure,statistical \
    --validate
```

### Backfill Features
```bash
python pipelines/transformation/backfill_features.py \
    --start 2025-10-01 \
    --end 2025-10-28 \
    --symbols BTC-USDT,ETH-USDT \
    --version v1 \
    --parallel 8
```

### Validate Features
```bash
python pipelines/validation/validate_features.py \
    --path data_lake/feature/v1/ \
    --registry feature_registry.yaml \
    --check-distributions \
    --check-correlations \
    --report reports/feature_validation.json
```

## Retention Policy

| Storage | Duration | Purpose |
|---------|----------|---------|
| Redis | 1 hour | Real-time serving |
| Hot SSD | 30 days | Active training |
| Warm HDD | 60 days | Recent backtesting |
| Cold S3 | 90 days | Historical analysis |

## Best Practices

1. **Version Features**: Always version (v1, v2) for reproducibility
2. **Document Everything**: Update registry with new features
3. **Validate Early**: Catch issues before training
4. **Monitor Drift**: Features change over time
5. **Serve Efficiently**: Use Redis for sub-ms latency
6. **Test Thoroughly**: Unit tests for each feature calculation
