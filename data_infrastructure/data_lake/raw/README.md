# Raw Layer

## Purpose
Immutable storage of original data as received from external sources. This is the "source of truth" for all downstream processing.

## Principles
1. **Immutability**: Never modify or delete raw data
2. **Fidelity**: Preserve original format and field names
3. **Completeness**: Store all fields, even if not immediately used
4. **Traceability**: Include metadata (ingestion_timestamp, source_id)

## Data Sources

### Exchange Data
- **WebSocket Streams**: Real-time trades, orderbook updates, klines
- **REST APIs**: Historical data backfill
- **Exchanges**: Binance, OKX, Bybit

### On-Chain Data
- **Glassnode**: Network metrics, exchange flows
- **Nansen**: Whale tracking, smart money movements
- **Direct RPC**: Blockchain transaction data

### Market Metadata
- **Exchange Info**: Trading pairs, fee schedules, limits
- **Symbol Mapping**: Cross-exchange symbol standardization

## Directory Structure

**Note**: Directory structure is created and ready. Currently contains only `.gitkeep` files. Actual data ingestion will occur in Tasks 28-29.

```
raw/
├── exchanges/
│   ├── binance/
│   │   ├── trades/
│   │   │   └── 2025/10/28/
│   │   │       ├── BTC-USDT_00.parquet
│   │   │       ├── BTC-USDT_01.parquet
│   │   │       └── ...
│   │   ├── orderbook/
│   │   │   └── 2025/10/28/
│   │   │       ├── BTC-USDT_snapshots_00.parquet
│   │   │       └── BTC-USDT_deltas_00.parquet
│   │   └── kline/
│   │       ├── 1m/2025/10/28/BTC-USDT_*.parquet
│   │       ├── 5m/2025/10/28/BTC-USDT_*.parquet
│   │       └── 1h/2025/10/28/BTC-USDT_*.parquet
│   ├── okx/
│   └── bybit/
├── onchain/
│   ├── glassnode/
│   │   └── 2025/10/28/
│   │       ├── active_addresses.parquet
│   │       ├── exchange_flows.parquet
│   │       └── whale_transactions.parquet
│   └── nansen/
│       └── 2025/10/28/
│           ├── smart_money_flows.parquet
│           └── token_god_mode.parquet
└── metadata/
    └── exchange_info/
        └── 2025/10/28/
            ├── binance_symbols.parquet
            └── binance_fees.parquet
```

## File Format

### Parquet Schema
- **Compression**: Snappy (fast write, moderate compression)
- **Row Group Size**: 64MB for optimal I/O
- **Encoding**: Dictionary encoding for low-cardinality columns

### Metadata Fields (Added to All Records)
```python
{
    "ingestion_timestamp": "2025-10-28T08:00:00.123Z",  # When data arrived
    "source_system": "binance_websocket_v1",
    "collector_version": "1.0.0",
    "record_checksum": "sha256_hash"  # For integrity verification
}
```

## Schema Examples

**Note**: Example schemas showing expected data format from exchanges. No actual data files exist yet.

### Raw Trade - Example Schema
```python
{
    # Original fields from exchange
    "E": 1698483600000,      # Event time
    "s": "BTCUSDT",          # Symbol
    "t": 123456789,          # Trade ID
    "p": "34567.89",         # Price
    "q": "0.12345",          # Quantity
    "T": 1698483600001,      # Trade time
    "m": True,               # Is buyer maker
    
    # Added metadata
    "ingestion_timestamp": "2025-10-28T08:00:00.123Z",
    "source_system": "binance_websocket_v1",
    "collector_version": "1.0.0"
}
```

### Raw Orderbook Snapshot
```python
{
    "E": 1698483600000,      # Event time
    "s": "BTCUSDT",
    "U": 1234567890,         # First update ID
    "u": 1234567900,         # Last update ID
    "b": [                   # Bids
        ["34567.89", "1.234"],
        ["34567.88", "2.345"]
    ],
    "a": [                   # Asks
        ["34567.90", "0.987"],
        ["34567.91", "1.876"]
    ],
    "ingestion_timestamp": "2025-10-28T08:00:00.123Z",
    "source_system": "binance_websocket_v1"
}
```

## File Naming Convention

```
{SYMBOL}_{SEQUENCE}.parquet

Examples:
- BTC-USDT_00.parquet  (first file of the day)
- BTC-USDT_01.parquet  (second file)
- ETH-USDT_00.parquet
```

**Sequence Number**: Increments when file size exceeds 256MB

## Partitioning Strategy

### Time-based (YYYY/MM/DD)
- Easy time-range queries
- Efficient archival to cold storage
- Aligned with daily batch processing

### Source-based
- Separate directories per exchange
- Isolated failure domains
- Exchange-specific processing

## Retention Policy

| Storage Tier | Duration | Location | Purpose |
|--------------|----------|----------|---------|
| Hot (SSD) | 30 days | Local NVMe | Fast access for recent data |
| Warm (HDD) | 60 days | Local HDD | Medium-term storage |
| Cold (S3) | Infinite | Object Storage | Long-term archival |

## Data Validation

### At Ingestion
- Timestamp is within reasonable range (not future, not too old)
- Required fields present
- Data types match expected schema
- File size tracking (detect truncation)

### Post-Ingestion (Async)
- Duplicate detection (same trade_id, timestamp)
- Sequence gap detection (missing trade IDs)
- Cross-source validation (compare Binance vs OKX)

## Access Patterns

### Write
- **Frequency**: Continuous (real-time streams)
- **Throughput**: 10k-100k records/second per symbol
- **Latency Target**: < 100ms from event to disk

### Read
- **Backfill Pipeline**: Sequential reads of date ranges
- **Replay**: Re-processing historical data for new features
- **Audit**: Compliance and debugging

## Monitoring

### Key Metrics
- **Ingestion Lag**: Time between event and storage
- **Write Throughput**: Records/second
- **Storage Growth**: GB/day per symbol
- **File Count**: Number of files created/day

### Alerts
- Ingestion lag > 1 second for 5 minutes
- No new data for 1 minute
- Disk usage > 80%
- Write errors > 0.1%

## Operations

### Backfill Historical Data
```bash
python pipelines/ingestion/rest_backfill.py \
    --exchange binance \
    --symbol BTC-USDT \
    --start 2025-01-01 \
    --end 2025-10-28 \
    --output data_lake/raw/exchanges/binance/trades/
```

### Verify Data Integrity
```bash
python pipelines/validation/verify_raw_data.py \
    --path data_lake/raw/exchanges/binance/trades/2025/10/28/ \
    --check-duplicates \
    --check-gaps \
    --check-checksums
```

### Archive to Cold Storage
```bash
python pipelines/archival/archive_to_s3.py \
    --source data_lake/raw/ \
    --older-than 30 \
    --destination s3://crypto-data-lake/raw/ \
    --delete-local
```

## Security

### Access Control
- **Write**: Data ingestion pipelines only
- **Read**: Data engineers, ML engineers (read-only)
- **Delete**: Never (immutable)

### Encryption
- At-rest: Filesystem encryption (LUKS)
- In-transit: TLS 1.3 for WebSocket/REST

## Troubleshooting

### Missing Data
1. Check ingestion pipeline logs
2. Verify exchange API status
3. Check disk space
4. Review network connectivity

### Duplicate Data
1. Normal for WebSocket reconnections
2. Handled in clean layer (deduplication)
3. If excessive, check collector logic

### Large Files
1. Increase file rotation frequency
2. Check for data quality issues (repeated records)
3. Verify compression is enabled
