# Data Lake Architecture Design

## Overview
Enterprise-grade multi-layer data lake architecture for cryptocurrency trading system, designed for scalability, data quality, and feature engineering efficiency.

## Architecture Layers

### 1. Raw Layer (`data_lake/raw/`)
**Purpose**: Immutable storage of original data as received from sources

**Data Sources**:
- Exchange WebSocket streams (tick data, orderbook updates)
- Exchange REST APIs (historical OHLCV, trade history)
- On-chain data providers (Glassnode, Nansen, blockchain nodes)
- Market data vendors

**Characteristics**:
- **Immutability**: Never modify or delete raw data
- **Format**: Parquet with snappy compression for columnar efficiency
- **Partitioning**: By date (YYYY/MM/DD) and data source
- **Schema**: Flexible, preserves original field names and types
- **Retention**: 90 days hot storage, infinite cold storage (S3)

**Directory Structure**:
```
raw/
├── exchanges/
│   ├── binance/
│   │   ├── trades/2025/10/28/BTC-USDT_*.parquet
│   │   ├── orderbook/2025/10/28/BTC-USDT_*.parquet
│   │   └── kline/2025/10/28/1m/BTC-USDT_*.parquet
│   ├── okx/
│   └── bybit/
├── onchain/
│   ├── glassnode/2025/10/28/*.parquet
│   └── nansen/2025/10/28/*.parquet
└── metadata/
    └── exchange_info/2025/10/28/*.parquet
```

### 2. Clean Layer (`data_lake/clean/`)
**Purpose**: Validated, deduplicated, and standardized data ready for analysis

**Transformations Applied**:
- **Deduplication**: Remove duplicate records based on composite keys
- **Validation**: Schema validation, range checks, null handling
- **Standardization**: 
  - UTC timezone conversion
  - Unified symbol naming (BTC/USDT → BTC-USDT)
  - Consistent data types (Decimal for prices, Int64 for timestamps)
- **Quality Flags**: Add data_quality_score, is_validated fields
- **Enrichment**: Add exchange_normalized, symbol_base, symbol_quote columns

**Characteristics**:
- **Format**: Parquet with gzip compression
- **Partitioning**: By symbol and date (optimized for time-series queries)
- **Schema**: Strict, versioned schemas with data quality metadata
- **Retention**: 60 days hot storage, 180 days warm storage

**Directory Structure**:
```
clean/
├── trades/
│   ├── BTC-USDT/2025/10/28/*.parquet
│   └── ETH-USDT/2025/10/28/*.parquet
├── orderbook_snapshots/
│   ├── BTC-USDT/2025/10/28/*.parquet
│   └── level/L2/BTC-USDT/2025/10/28/*.parquet
├── klines/
│   ├── 1m/BTC-USDT/2025/10/*.parquet
│   ├── 5m/BTC-USDT/2025/10/*.parquet
│   └── 1h/BTC-USDT/2025/10/*.parquet
└── onchain_metrics/
    └── BTC/2025/10/*.parquet
```

### 3. Feature Layer (`data_lake/feature/`)
**Purpose**: Engineered features optimized for ML model training and inference

**Feature Categories**:
- **Technical Indicators**: RSI, MACD, Bollinger Bands, etc. (20+ indicators)
- **Market Microstructure**: Order flow imbalance, bid-ask spread, volume profile
- **Statistical Features**: Returns, volatility, correlation matrices
- **On-chain Features**: Active addresses, exchange flows, whale movements
- **Sentiment Features**: Funding rates, open interest, liquidations
- **Time Features**: Hour of day, day of week, market session

**Feature Engineering Pipeline**:
1. Load clean data for specified time window
2. Calculate technical indicators using vectorized operations
3. Compute rolling statistics with various windows (5m, 15m, 1h, 4h, 1d)
4. Generate cross-asset features (BTC dominance, correlation)
5. Add lagged features for temporal dependencies
6. Validate feature distributions and flag anomalies

**Characteristics**:
- **Format**: Parquet with feature metadata embedded
- **Partitioning**: By model_version, symbol, date
- **Schema**: Versioned with backward compatibility
- **Feature Store Integration**: Compatible with Feast/Tecton
- **Retention**: 30 days hot, 90 days warm, versions archived indefinitely

**Directory Structure**:
```
feature/
├── v1/  # Feature version
│   ├── technical_indicators/
│   │   ├── BTC-USDT/2025/10/*.parquet
│   │   └── metadata.json  # Feature definitions
│   ├── microstructure/
│   ├── statistical/
│   └── onchain/
├── v2/  # New feature version
└── feature_registry.yaml  # Feature catalog
```

**Feature Metadata Schema**:
```yaml
feature_name: rsi_14
feature_type: technical_indicator
data_type: float64
valid_range: [0, 100]
calculation_window: 14_periods
dependencies: [close_price]
version: v1
created_at: 2025-10-28
owner: ml_team
description: "14-period Relative Strength Index"
```

### 4. Snapshots Layer (`data_lake/snapshots/`)
**Purpose**: Point-in-time snapshots for model training reproducibility and auditing

**Snapshot Types**:
- **Training Snapshots**: Complete dataset used for specific model training run
- **Backtesting Snapshots**: Historical data frozen for strategy validation
- **Compliance Snapshots**: Regulatory-required data preservation
- **Emergency Snapshots**: Pre-deployment state for rollback capability

**Snapshot Metadata**:
```yaml
snapshot_id: train_20251028_v1
created_at: 2025-10-28T08:00:00Z
purpose: lightgbm_model_training
data_sources:
  - clean/trades/2025-09-28_to_2025-10-28
  - feature/v1/technical_indicators/2025-09-28_to_2025-10-28
symbols: [BTC-USDT, ETH-USDT]
train_period: [2025-09-28, 2025-10-21]
validation_period: [2025-10-21, 2025-10-25]
test_period: [2025-10-25, 2025-10-28]
total_records: 1_234_567
checksum: sha256_hash
storage_location: s3://snapshots/train_20251028_v1/
```

**Characteristics**:
- **Immutability**: Read-only after creation
- **Compression**: High compression ratio (zstd for archival)
- **Validation**: SHA-256 checksums for integrity verification
- **Metadata**: Rich metadata for reproducibility
- **Retention**: Permanent (moved to cold storage after 180 days)

**Directory Structure**:
```
snapshots/
├── training/
│   ├── train_20251028_v1/
│   │   ├── data/*.parquet
│   │   ├── metadata.yaml
│   │   └── manifest.json
│   └── train_20251027_v1/
├── backtesting/
│   └── backtest_20251028_strategy_v2/
├── compliance/
│   └── monthly/2025-10/
└── emergency/
    └── pre_deploy_20251028/
```

## Data Flow Pipeline

```
External Sources
    ↓
[Ingestion Layer] → Raw Layer (Kafka Topics)
    ↓
[Validation & Cleaning] → Clean Layer
    ↓
[Feature Engineering] → Feature Layer
    ↓
[Snapshot Creation] → Snapshots Layer
    ↓
[ML Training / Backtesting / Live Trading]
```

## Data Governance

### Access Control (RBAC)
- **Data Engineer**: Full access to raw/clean/feature layers
- **ML Engineer**: Read access to clean/feature, write to snapshots
- **Quantitative Analyst**: Read access to all layers
- **Trading System**: Read-only access to feature layer (production features)
- **Auditor**: Read-only access to snapshots layer

### Data Quality SLAs
- **Latency**: 
  - Raw layer: < 100ms from source event
  - Clean layer: < 5s from raw ingestion
  - Feature layer: < 30s for real-time features
- **Completeness**: > 99.9% for primary trading pairs
- **Accuracy**: 100% schema validation pass rate
- **Availability**: 99.99% uptime for read operations

### Monitoring & Alerting
- **Data Freshness**: Alert if data gap > 1 minute
- **Schema Drift**: Alert on unexpected schema changes
- **Volume Anomalies**: Alert on 50%+ deviation from baseline
- **Quality Degradation**: Alert if validation failures > 0.1%

## Technology Stack

### Storage
- **Hot Storage**: Local SSD (NVMe) for last 30 days
- **Warm Storage**: HDD for 30-180 days
- **Cold Storage**: S3-compatible object storage (>180 days)

### Compute
- **Batch Processing**: Apache Spark / Pandas for ETL
- **Stream Processing**: Kafka Streams / Flink for real-time
- **Feature Serving**: Redis for low-latency feature lookup

### Orchestration
- **Pipeline Scheduler**: Prefect for DAG management
- **Data Catalog**: Custom YAML-based catalog + metadata DB
- **Lineage Tracking**: SQLite for lightweight lineage

## Partitioning Strategy

### Time-based Partitioning
```
Partition by: YEAR/MONTH/DAY
Example: /2025/10/28/data.parquet
Benefits: Easy time-range queries, efficient archival
```

### Symbol-based Partitioning
```
Partition by: SYMBOL/YEAR/MONTH
Example: BTC-USDT/2025/10/data.parquet
Benefits: Parallel processing per symbol, symbol-specific queries
```

### Hybrid Partitioning (Recommended)
```
Partition by: SYMBOL/YEAR/MONTH/DAY
Example: BTC-USDT/2025/10/28/data.parquet
Benefits: Optimized for both symbol filtering and time-range queries
```

## Backup & Recovery

### Backup Strategy
- **Incremental**: Every 6 hours to warm storage
- **Full Snapshot**: Daily at 00:00 UTC to cold storage
- **Cross-region Replication**: Weekly snapshots to secondary region

### Recovery Procedures
- **Point-in-time Recovery**: Restore to any snapshot within retention period
- **Disaster Recovery**: RTO < 4 hours, RPO < 15 minutes
- **Data Corruption**: Automatic validation with rollback to last known good state

### Retention Policy
| Layer | Hot (SSD) | Warm (HDD) | Cold (S3) | Total |
|-------|-----------|------------|-----------|-------|
| Raw | 30 days | 60 days | Infinite | Infinite |
| Clean | 30 days | 60 days | 180 days | 270 days |
| Feature | 30 days | 60 days | 90 days | 180 days |
| Snapshots | - | 180 days | Infinite | Infinite |

## Schema Evolution

### Versioning Strategy
- **Major Version (v1 → v2)**: Breaking changes, requires migration
- **Minor Version (v1.1 → v1.2)**: Backward-compatible additions
- **Patch Version (v1.1.0 → v1.1.1)**: Bug fixes, no schema change

### Migration Process
1. Create new schema version in parallel
2. Dual-write to both old and new versions (transition period)
3. Validate new version with shadow mode
4. Switch read traffic to new version
5. Deprecate old version after grace period (30 days)

## Performance Optimization

### File Sizing
- **Target Size**: 128MB - 512MB per file (optimal for Parquet)
- **Row Group Size**: 64MB (balance compression and query performance)
- **Avoid**: Many small files (<10MB) or very large files (>1GB)

### Compression
- **Raw Layer**: Snappy (fast compression for high-throughput writes)
- **Clean Layer**: Gzip (balanced compression ratio)
- **Feature Layer**: Gzip (query performance)
- **Snapshots**: Zstd (maximum compression for archival)

### Indexing
- **Column Pruning**: Store only necessary columns in Parquet
- **Predicate Pushdown**: Filter at file metadata level
- **Statistics**: Min/max/null_count in Parquet footer for pruning

## Cost Optimization

### Storage Cost Estimates (per TB/month)
- **Hot (SSD)**: $100-150
- **Warm (HDD)**: $20-30
- **Cold (S3)**: $5-10
- **Glacier Archive**: $1-2

### Expected Storage Growth
- **Raw Layer**: ~10GB/day for 10 symbols
- **Clean Layer**: ~5GB/day (50% reduction via deduplication)
- **Feature Layer**: ~8GB/day (feature explosion)
- **Snapshots**: ~20GB/snapshot (weekly)

**Annual Cost Projection**: ~$5,000 - $8,000 for 10 symbols

## Future Enhancements
1. **Delta Lake Integration**: ACID transactions and time travel
2. **Feature Store**: Dedicated Feast or Tecton deployment
3. **Data Mesh**: Decentralized ownership per domain
4. **Real-time OLAP**: ClickHouse for sub-second analytics
5. **ML Feature Platform**: Automated feature discovery and validation
