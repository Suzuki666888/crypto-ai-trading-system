# Clean Layer

## Purpose
Validated, deduplicated, and standardized data ready for analysis and feature engineering.

## Transformations Applied

### 1. Deduplication
Remove duplicate records based on composite keys:
- **Trades**: (exchange, symbol, trade_id, timestamp)
- **Orderbook**: (exchange, symbol, timestamp, checksum)
- **Klines**: (exchange, symbol, timeframe, timestamp)

**Method**: Keep first occurrence, log duplicates for monitoring

### 2. Validation
- **Schema Validation**: All fields present and correct types
- **Range Checks**: Price > 0, volume > 0, timestamp reasonable
- **Null Handling**: Flag nulls, apply default values or interpolation
- **Anomaly Detection**: Flag outliers (price spikes > 10%, volume > 100x median)

### 3. Standardization

#### Timezone Conversion
- **Raw**: Mixed timezones (exchange local time)
- **Clean**: UTC only, stored as Unix timestamp (milliseconds)

#### Symbol Naming
- **Raw**: "BTCUSDT", "BTC/USDT", "BTC_USDT" (exchange-specific)
- **Clean**: "BTC-USDT" (unified format)

#### Data Types
- **Prices**: Decimal(18, 8) for precision
- **Timestamps**: Int64 (Unix ms)
- **Enums**: side = 'buy' | 'sell', not 1/0 or True/False

#### Field Renaming
Standardize field names across exchanges:
```python
Raw (Binance):     Clean (Unified):
"E"         →      "event_timestamp"
"s"         →      "symbol"
"p"         →      "price"
"q"         →      "quantity"
"T"         →      "trade_timestamp"
"m"         →      "is_buyer_maker"
```

### 4. Enrichment
Add computed fields:
- `symbol_base`: "BTC" from "BTC-USDT"
- `symbol_quote`: "USDT" from "BTC-USDT"
- `exchange_normalized`: Lowercase exchange name
- `date`: Date extracted from timestamp (for partitioning)
- `hour`: Hour of day (0-23)
- `trade_value`: price * quantity

### 5. Quality Scoring
Add data quality metadata:
```python
{
    "data_quality_score": 0.98,  # 0-1 scale
    "quality_flags": {
        "has_duplicates": False,
        "has_nulls": False,
        "has_outliers": True,
        "outlier_reason": "price_spike_3_sigma"
    },
    "is_validated": True,
    "validation_timestamp": "2025-10-28T08:05:00Z"
}
```

## Directory Structure

**Note**: The directory structure below shows the design. Currently directories contain only `.gitkeep` placeholder files. Actual Parquet data files will be created by Tasks 28-30 (ingestion and cleaning pipelines).

```
clean/
├── trades/
│   ├── BTC-USDT/
│   │   └── 2025/10/28/
│   │       ├── part_00.parquet
│   │       └── part_01.parquet
│   ├── ETH-USDT/
│   └── SOL-USDT/
├── orderbook_snapshots/
│   ├── L2/  # Aggregated orderbook (price levels)
│   │   ├── BTC-USDT/2025/10/28/*.parquet
│   │   └── ETH-USDT/2025/10/28/*.parquet
│   └── L3/  # Full orderbook (individual orders)
│       └── BTC-USDT/2025/10/28/*.parquet
├── klines/
│   ├── 1m/
│   │   ├── BTC-USDT/2025/10/*.parquet
│   │   └── ETH-USDT/2025/10/*.parquet
│   ├── 5m/
│   ├── 15m/
│   ├── 1h/
│   ├── 4h/
│   └── 1d/
├── onchain_metrics/
│   ├── BTC/2025/10/*.parquet
│   ├── ETH/2025/10/*.parquet
│   └── aggregated/2025/10/*.parquet
└── metadata/
    ├── symbols/
    │   └── active_symbols_2025-10-28.parquet
    └── exchanges/
        └── fee_schedules_2025-10-28.parquet
```

## Schema Examples

**Note**: These are example schemas showing the target data format. No actual Parquet files exist yet (will be created in Tasks 28-30).

### Clean Trade - Example Schema
```python
{
    # Standardized fields
    "timestamp": 1698483600001,        # Unix ms, UTC
    "exchange": "binance",
    "symbol": "BTC-USDT",
    "symbol_base": "BTC",
    "symbol_quote": "USDT",
    "trade_id": 123456789,
    "price": Decimal("34567.89"),
    "quantity": Decimal("0.12345"),
    "side": "buy",                     # "buy" or "sell"
    "is_maker": False,
    "trade_value": Decimal("4267.88"), # price * quantity
    
    # Time-based fields for analytics
    "date": "2025-10-28",
    "hour": 8,
    "day_of_week": 1,                  # Monday = 1
    
    # Quality metadata
    "data_quality_score": 0.99,
    "is_validated": True,
    "validation_timestamp": "2025-10-28T08:05:00Z",
    "source_file": "raw/exchanges/binance/trades/2025/10/28/BTC-USDT_00.parquet"
}
```

### Clean Orderbook Snapshot (L2)
```python
{
    "timestamp": 1698483600000,
    "exchange": "binance",
    "symbol": "BTC-USDT",
    "bids": [
        {"price": Decimal("34567.89"), "quantity": Decimal("1.234"), "level": 0},
        {"price": Decimal("34567.88"), "quantity": Decimal("2.345"), "level": 1},
        # ... up to 20 levels
    ],
    "asks": [
        {"price": Decimal("34567.90"), "quantity": Decimal("0.987"), "level": 0},
        {"price": Decimal("34567.91"), "quantity": Decimal("1.876"), "level": 1},
        # ... up to 20 levels
    ],
    "spread": Decimal("0.01"),         # best_ask - best_bid
    "mid_price": Decimal("34567.895"), # (best_bid + best_ask) / 2
    "total_bid_volume": Decimal("45.678"),
    "total_ask_volume": Decimal("38.912"),
    "imbalance": 0.079,                # (bid_vol - ask_vol) / (bid_vol + ask_vol)
    "data_quality_score": 1.0,
    "checksum": 1234567890             # For validation
}
```

### Clean Kline (OHLCV)
```python
{
    "timestamp": 1698483600000,        # Candle open time
    "exchange": "binance",
    "symbol": "BTC-USDT",
    "timeframe": "5m",
    "open": Decimal("34567.89"),
    "high": Decimal("34598.12"),
    "low": Decimal("34532.45"),
    "close": Decimal("34576.23"),
    "volume": Decimal("123.456"),
    "quote_volume": Decimal("4267890.12"),
    "num_trades": 1234,
    "taker_buy_volume": Decimal("67.890"),
    "taker_buy_quote_volume": Decimal("2345678.90"),
    
    # Derived metrics
    "vwap": Decimal("34571.23"),       # Volume-weighted average price
    "typical_price": Decimal("34568.93"), # (high + low + close) / 3
    "price_change": Decimal("8.34"),   # close - open
    "price_change_pct": 0.000241,      # (close - open) / open
    
    "data_quality_score": 1.0,
    "is_validated": True
}
```

## File Format

- **Format**: Parquet with Gzip compression
- **Row Group Size**: 64MB
- **Sorting**: Pre-sorted by (symbol, timestamp) for query efficiency
- **Statistics**: Min/max/null_count embedded for predicate pushdown

## Partitioning

### By Symbol and Date
```
SYMBOL/YYYY/MM/DD/part_XX.parquet
```

**Benefits**:
- Symbol filtering is instant (directory pruning)
- Time-range queries are efficient
- Parallel processing per symbol
- Easy to archive specific symbols

### Partition Size
- **Target**: 256MB - 512MB per partition
- **Records**: ~1M - 5M trades per file
- **Time Window**: Varies by symbol volume (1-24 hours)

## Data Quality Metrics

### Completeness
```
Completeness = (Records with all required fields) / (Total records)
Target: > 99.9%
```

### Accuracy
```
Accuracy = (Records passing validation) / (Total records)
Target: > 99.5%
```

### Timeliness
```
Timeliness = (Current time - Latest record timestamp)
Target: < 5 seconds
```

### Uniqueness
```
Uniqueness = 1 - (Duplicate records / Total records)
Target: 100% (no duplicates)
```

## Validation Rules

### Trade Validation
```python
def validate_trade(trade):
    checks = [
        trade.price > 0,
        trade.quantity > 0,
        trade.timestamp > 0,
        trade.side in ['buy', 'sell'],
        trade.symbol.count('-') == 1,  # e.g., BTC-USDT
        0 < trade.timestamp < now() + 1000,  # Not in future
        trade.trade_value == trade.price * trade.quantity
    ]
    return all(checks)
```

### Orderbook Validation
```python
def validate_orderbook(ob):
    checks = [
        len(ob.bids) > 0 and len(ob.asks) > 0,
        ob.bids[0].price < ob.asks[0].price,  # No crossed book
        all(b.price > 0 and b.quantity > 0 for b in ob.bids),
        all(a.price > 0 and a.quantity > 0 for a in ob.asks),
        ob.spread > 0,
        ob.imbalance >= -1 and ob.imbalance <= 1
    ]
    return all(checks)
```

## Processing Pipeline

```python
# Pseudo-code for clean layer pipeline
def clean_pipeline(raw_data_path, output_path):
    # 1. Load raw data
    df = pd.read_parquet(raw_data_path)
    
    # 2. Deduplicate
    df = df.drop_duplicates(subset=['exchange', 'symbol', 'trade_id', 'timestamp'])
    
    # 3. Standardize
    df['symbol'] = df['symbol'].str.replace('/', '-').str.replace('_', '-')
    df['timestamp'] = pd.to_datetime(df['timestamp']).astype('int64') // 1e6
    df['price'] = df['price'].astype('float64')
    
    # 4. Validate
    df['is_valid'] = df.apply(validate_trade, axis=1)
    validation_rate = df['is_valid'].mean()
    
    # 5. Quality scoring
    df['data_quality_score'] = compute_quality_score(df)
    
    # 6. Enrich
    df['symbol_base'] = df['symbol'].str.split('-').str[0]
    df['symbol_quote'] = df['symbol'].str.split('-').str[1]
    df['trade_value'] = df['price'] * df['quantity']
    
    # 7. Save
    df.to_parquet(output_path, compression='gzip', index=False)
    
    # 8. Metrics
    return {
        'records_processed': len(df),
        'duplicates_removed': len(raw_df) - len(df),
        'validation_rate': validation_rate,
        'avg_quality_score': df['data_quality_score'].mean()
    }
```

## Monitoring

### Pipeline Metrics
- **Processing Time**: Time to transform raw → clean
- **Throughput**: Records processed per second
- **Validation Rate**: % of records passing validation
- **Deduplication Rate**: % of duplicates removed

### Data Metrics
- **Data Completeness**: % of expected data points present
- **Data Freshness**: Age of most recent record
- **Quality Score Distribution**: P50/P90/P99 quality scores

### Alerts
- Validation rate < 99% for 5 minutes
- Processing lag > 10 seconds
- Data gap > 1 minute
- Quality score drops below 0.95

## Operations

### Run Cleaning Pipeline
```bash
python pipelines/transformation/cleaning_pipeline.py \
    --input data_lake/raw/exchanges/binance/trades/2025/10/28/ \
    --output data_lake/clean/trades/BTC-USDT/2025/10/28/ \
    --symbol BTC-USDT \
    --validate \
    --log-level INFO
```

### Validate Clean Data
```bash
python pipelines/validation/validate_clean_data.py \
    --path data_lake/clean/trades/BTC-USDT/2025/10/28/ \
    --check-schema \
    --check-quality \
    --report-path reports/validation_2025-10-28.json
```

### Backfill Clean Data
```bash
python pipelines/transformation/backfill_clean.py \
    --start 2025-10-01 \
    --end 2025-10-28 \
    --symbols BTC-USDT,ETH-USDT \
    --parallel 4
```

## Retention Policy

| Storage | Duration | Purpose |
|---------|----------|---------|
| Hot SSD | 30 days | Active analysis |
| Warm HDD | 60 days | Recent backtesting |
| Cold S3 | 180 days | Long-term archive |

## Troubleshooting

### Low Validation Rate
1. Check raw data quality
2. Review validation rules (too strict?)
3. Investigate specific failure patterns
4. Alert data provider if systematic issue

### High Duplicate Rate
1. Check raw ingestion (duplicate collection?)
2. Verify deduplication logic
3. Investigate WebSocket reconnection logic

### Missing Data
1. Check upstream raw layer
2. Verify pipeline completion
3. Check disk space and permissions
4. Review processing logs for errors
