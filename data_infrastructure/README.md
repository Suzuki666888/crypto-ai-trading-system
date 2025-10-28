# Data Infrastructure

Enterprise-grade data infrastructure for AI-powered cryptocurrency trading system.

## 📁 Directory Structure

**Current Status**: Task 16 completed - directory structure and documentation ready. Directories are currently empty (`.gitkeep` placeholders) and will be populated during Tasks 28-45 (data ingestion and ETL pipelines).



```
data_infrastructure/
├── data_lake/              # Multi-layer data lake
│   ├── raw/               # Immutable source data
│   ├── clean/             # Validated & standardized data
│   ├── feature/           # Engineered features for ML
│   └── snapshots/         # Point-in-time snapshots
├── schemas/               # Database schemas & DDL
│   ├── clickhouse/       # ClickHouse table definitions
│   ├── timescale/        # TimescaleDB hypertables
│   └── feature_store/    # Feature registry schemas
├── pipelines/             # ETL/ELT pipeline code
│   ├── ingestion/        # Data collectors (WebSocket, REST)
│   ├── transformation/   # Data cleaning & feature engineering
│   ├── validation/       # Data quality checks
│   └── orchestration/    # Prefect DAGs
├── monitoring/            # Monitoring & alerting
│   ├── data_quality/     # Quality metrics & reports
│   ├── performance/      # Pipeline performance tracking
│   └── alerts/           # Alert configurations
└── docs/                  # Documentation
    ├── DATA_LAKE_ARCHITECTURE.md
    ├── SCHEMA_DESIGN.md
    ├── PIPELINE_GUIDE.md
    └── OPERATIONS_RUNBOOK.md
```

## 🎯 Components

### Data Lake (4-Layer Architecture)
1. **Raw Layer**: Immutable source data from exchanges and on-chain sources
2. **Clean Layer**: Validated, deduplicated, standardized data
3. **Feature Layer**: Engineered features for ML models
4. **Snapshots Layer**: Point-in-time data for reproducibility

See [DATA_LAKE_ARCHITECTURE.md](docs/DATA_LAKE_ARCHITECTURE.md) for details.

### Time-Series Database
- **Evaluation**: ClickHouse vs TimescaleDB (Task 17)
- **Use Cases**: High-frequency tick data, orderbook snapshots, real-time analytics
- **Requirements**: Sub-second query latency, billions of rows, columnar compression

### Streaming Pipeline
- **Message Queue**: Apache Kafka for real-time data ingestion
- **Stream Processing**: Kafka Streams for on-the-fly transformations
- **Topics**: trades, orderbook, klines, onchain_events

### Data Quality Framework
- **Validation**: Schema validation, range checks, anomaly detection
- **Monitoring**: Data freshness, completeness, accuracy metrics
- **Alerting**: Slack/Telegram notifications for critical issues
- **Reporting**: Daily data quality reports

## 🚀 Quick Start

### 1. Initialize Data Lake
```bash
# Create directory structure
python data_infrastructure/scripts/init_data_lake.py

# Verify structure
tree data_infrastructure/data_lake/
```

### 2. Setup Time-Series Database
```bash
# Install dependencies
pip install clickhouse-driver psycopg2-binary

# Initialize ClickHouse (if selected)
python data_infrastructure/scripts/setup_clickhouse.py

# Or TimescaleDB
python data_infrastructure/scripts/setup_timescale.py
```

### 3. Run Data Pipeline
```bash
# Start Kafka (if using)
docker-compose up -d kafka

# Run ingestion pipeline
python data_infrastructure/pipelines/ingestion/websocket_collector.py

# Run transformation pipeline
python data_infrastructure/pipelines/transformation/cleaning_pipeline.py
```

## 📊 Data Schemas

**Note**: The following schemas are design examples for Task 17-24 implementation. No actual database tables or Parquet files exist yet.

### Tick Data (Raw Trades) - Example Schema
```sql
CREATE TABLE trades (
    timestamp DateTime64(3),
    exchange LowCardinality(String),
    symbol LowCardinality(String),
    trade_id UInt64,
    price Decimal(18, 8),
    quantity Decimal(18, 8),
    side Enum8('buy' = 1, 'sell' = 2),
    is_maker Bool
) ENGINE = MergeTree()
PARTITION BY toYYYYMMDD(timestamp)
ORDER BY (exchange, symbol, timestamp, trade_id);
```

### Orderbook Snapshots - Example Schema
```sql
CREATE TABLE orderbook_snapshots (
    timestamp DateTime64(3),
    exchange LowCardinality(String),
    symbol LowCardinality(String),
    bids Array(Tuple(price Decimal(18,8), quantity Decimal(18,8))),
    asks Array(Tuple(price Decimal(18,8), quantity Decimal(18,8))),
    checksum UInt64
) ENGINE = MergeTree()
PARTITION BY toYYYYMMDD(timestamp)
ORDER BY (exchange, symbol, timestamp);
```

### OHLCV Klines - Example Schema
```sql
CREATE TABLE klines (
    timestamp DateTime64(3),
    exchange LowCardinality(String),
    symbol LowCardinality(String),
    timeframe Enum8('1m'=1, '5m'=2, '15m'=3, '1h'=4, '4h'=5, '1d'=6),
    open Decimal(18, 8),
    high Decimal(18, 8),
    low Decimal(18, 8),
    close Decimal(18, 8),
    volume Decimal(18, 8),
    quote_volume Decimal(18, 8),
    num_trades UInt32
) ENGINE = MergeTree()
PARTITION BY (timeframe, toYYYYMM(timestamp))
ORDER BY (exchange, symbol, timeframe, timestamp);
```

## 🔧 Configuration

### Environment Variables
```bash
# Time-Series Database
TIMESERIES_DB=clickhouse  # or timescale
CLICKHOUSE_HOST=localhost
CLICKHOUSE_PORT=9000

# Kafka
KAFKA_BOOTSTRAP_SERVERS=localhost:9092

# S3 Storage
S3_BUCKET=crypto-data-lake
S3_REGION=us-east-1

# Monitoring
SLACK_WEBHOOK_URL=https://hooks.slack.com/...
PROMETHEUS_PORT=9090
```

## 📈 Monitoring

### Key Metrics
- **Data Latency**: Time from event to storage
- **Ingestion Rate**: Records/second per source
- **Data Quality Score**: Validation pass rate
- **Storage Usage**: Per layer and per symbol
- **Query Performance**: P50/P95/P99 latency

### Dashboards
- Grafana dashboard for real-time monitoring
- Daily data quality reports
- Weekly storage utilization reports

## 🔒 Security & Governance

### Access Control (RBAC)
- Data Engineers: Full access
- ML Engineers: Read clean/feature, write snapshots
- Quants: Read-only access
- Trading System: Read-only production features

### Audit Logging
- All data access logged with user, timestamp, query
- Retention: 1 year in audit log database

### Data Retention
| Layer | Hot | Warm | Cold | Total |
|-------|-----|------|------|-------|
| Raw | 30d | 60d | ∞ | ∞ |
| Clean | 30d | 60d | 180d | 270d |
| Feature | 30d | 60d | 90d | 180d |
| Snapshots | - | 180d | ∞ | ∞ |

## 🧪 Testing

### Synthetic Data Generation
```bash
# Generate test tick data
python data_infrastructure/pipelines/testing/generate_synthetic_ticks.py \
    --symbol BTC-USDT \
    --start 2025-10-01 \
    --end 2025-10-28 \
    --output data_lake/raw/test/
```

### Data Quality Tests
```bash
# Run validation suite
pytest data_infrastructure/tests/test_data_quality.py

# Run integration tests
pytest data_infrastructure/tests/test_pipelines.py
```

## 📚 Documentation

- [Data Lake Architecture](docs/DATA_LAKE_ARCHITECTURE.md) - Multi-layer design
- [Schema Design Guide](docs/SCHEMA_DESIGN.md) - Database schemas (coming soon)
- [Pipeline Development](docs/PIPELINE_GUIDE.md) - ETL/ELT patterns (coming soon)
- [Operations Runbook](docs/OPERATIONS_RUNBOOK.md) - Day-to-day operations (coming soon)

## 🛠️ Technology Stack

- **Storage**: Parquet files + ClickHouse/TimescaleDB
- **Streaming**: Apache Kafka
- **Processing**: Pandas, Polars for batch ETL
- **Orchestration**: Prefect for workflow management
- **Monitoring**: Prometheus + Grafana
- **Object Storage**: S3-compatible (Replit integration)

## 📞 Support

For issues or questions:
1. Check documentation in `docs/`
2. Review runbook for common operations
3. Contact data engineering team

## 🗺️ Roadmap

- [x] Task 16: Data lake layer design
- [ ] Task 17: Time-series DB evaluation
- [ ] Task 18-24: Schema design
- [ ] Task 25-27: Partitioning & ETL
- [ ] Task 28-30: Ingestion pipelines
- [ ] Task 31-38: Monitoring & backup
- [ ] Task 39-41: Kafka & ClickHouse integration
- [ ] Task 42-45: Testing & quality assurance
