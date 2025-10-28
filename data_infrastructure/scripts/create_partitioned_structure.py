#!/usr/bin/env python3
"""
Create Realistic Partitioned Data Lake Structure

Creates date-partitioned directories and sample manifest files to match
the documented architecture.
"""

import os
from datetime import datetime, timedelta
from pathlib import Path
import json


def create_date_partitions(base_path, symbols, start_date, days=7):
    """Create date-partitioned directories (YYYY/MM/DD structure)"""
    
    created = []
    
    for symbol in symbols:
        for i in range(days):
            date = start_date - timedelta(days=i)
            year, month, day = date.strftime("%Y"), date.strftime("%m"), date.strftime("%d")
            
            # Raw layer partitions
            raw_paths = [
                f"data_lake/raw/exchanges/binance/trades/{year}/{month}/{day}",
                f"data_lake/raw/exchanges/binance/orderbook/{year}/{month}/{day}",
                f"data_lake/raw/exchanges/binance/kline/1m/{year}/{month}/{day}",
                f"data_lake/raw/exchanges/binance/kline/5m/{year}/{month}/{day}",
            ]
            
            # Clean layer partitions  
            clean_paths = [
                f"data_lake/clean/trades/{symbol}/{year}/{month}/{day}",
                f"data_lake/clean/klines/5m/{symbol}/{year}/{month}",
                f"data_lake/clean/orderbook_snapshots/L2/{symbol}/{year}/{month}/{day}",
            ]
            
            # Feature layer partitions
            feature_paths = [
                f"data_lake/feature/v1/technical_indicators/{symbol}/{year}/{month}",
                f"data_lake/feature/v1/microstructure/{symbol}/{year}/{month}",
            ]
            
            for path in raw_paths + clean_paths + feature_paths:
                full_path = os.path.join(base_path, path)
                os.makedirs(full_path, exist_ok=True)
                
                # Create .gitkeep in each leaf directory
                gitkeep_path = os.path.join(full_path, ".gitkeep")
                if not os.path.exists(gitkeep_path):
                    with open(gitkeep_path, 'w') as f:
                        f.write(f"# Partition: {symbol} - {date.strftime('%Y-%m-%d')}\n")
                    created.append(full_path)
    
    return created


def create_snapshot_manifests(base_path):
    """Create sample snapshot manifests"""
    
    # Training snapshot example
    training_snapshot = {
        "snapshot_id": "train_20251028_lightgbm_v1",
        "version": "1.0.0",
        "created_at": "2025-10-28T08:00:00Z",
        "purpose": "lightgbm_model_training",
        
        "files": [
            {
                "path": "data/clean_trades.parquet",
                "size_bytes": 1234567890,
                "checksum": "sha256:abc123def456...",
                "record_count": 987654,
                "columns": ["timestamp", "symbol", "price", "volume", "side"]
            },
            {
                "path": "data/features_v1.parquet",
                "size_bytes": 2345678901,
                "checksum": "sha256:def456ghi789...",
                "record_count": 987654,
                "columns": ["timestamp", "symbol", "rsi_14", "macd", "bb_width"]
            }
        ],
        
        "total_size_bytes": 3580246791,
        "total_files": 2,
        "integrity_verified": True,
        "verification_timestamp": "2025-10-28T08:05:00Z"
    }
    
    training_metadata = {
        "snapshot_id": "train_20251028_lightgbm_v1",
        "created_at": "2025-10-28T08:00:00Z",
        "purpose": "lightgbm_model_training",
        "model_type": "lightgbm_classifier",
        "model_version": "v1.2.3",
        
        "symbols": ["BTC-USDT", "ETH-USDT"],
        "train_period": ["2025-09-28", "2025-10-21"],
        "validation_period": ["2025-10-21", "2025-10-25"],
        "test_period": ["2025-10-25", "2025-10-28"],
        
        "total_records": 1234567,
        "feature_count": 87,
        "feature_version": "v1",
        
        "storage_location": "s3://crypto-snapshots/training/train_20251028_lightgbm_v1/",
        "storage_size_gb": 12.5,
        "created_by": "ml_engineer"
    }
    
    # Create snapshot directories
    snapshot_dir = os.path.join(base_path, "data_lake/snapshots/training/train_20251028_lightgbm_v1")
    os.makedirs(snapshot_dir, exist_ok=True)
    
    # Save manifest
    manifest_path = os.path.join(snapshot_dir, "manifest.json")
    with open(manifest_path, 'w') as f:
        json.dump(training_snapshot, f, indent=2)
    
    # Save metadata as JSON (YAML requires pyyaml)
    metadata_path = os.path.join(snapshot_dir, "metadata.json")
    with open(metadata_path, 'w') as f:
        json.dump(training_metadata, f, indent=2)
    
    # Backtesting snapshot
    backtest_dir = os.path.join(base_path, "data_lake/snapshots/backtesting/backtest_20251028_momentum_v3")
    os.makedirs(backtest_dir, exist_ok=True)
    
    backtest_metadata = {
        "snapshot_id": "backtest_20251028_momentum_v3",
        "created_at": "2025-10-28T10:00:00Z",
        "purpose": "momentum_strategy_validation",
        "strategy_version": "v3",
        "symbols": ["BTC-USDT", "ETH-USDT"],
        "period": ["2025-01-01", "2025-10-28"],
        "timeframe": "5m",
        "total_candles": 245678
    }
    
    backtest_metadata_path = os.path.join(backtest_dir, "metadata.json")
    with open(backtest_metadata_path, 'w') as f:
        json.dump(backtest_metadata, f, indent=2)
    
    print(f"✅ Created snapshot manifests:")
    print(f"   - {manifest_path}")
    print(f"   - {metadata_path}")
    print(f"   - {backtest_metadata_path}")


def create_missing_docs(base_path):
    """Create referenced but missing documentation files"""
    
    docs_dir = os.path.join(base_path, "docs")
    
    # Schema Design Guide (stub)
    schema_doc = """# Schema Design Guide

## Overview
Database schema design for time-series cryptocurrency data.

**Status**: To be completed in Task 18-24

## Schemas to Design

### Task 18: Tick Data (Raw Trades)
- Timestamp, exchange, symbol, trade_id, price, quantity, side
- Partitioned by exchange and date

### Task 19: Orderbook Snapshots
- L2: Aggregated price levels (top 20 bids/asks)
- L3: Full orderbook with individual orders

### Task 20: OHLCV Klines
- Multiple timeframes: 1m, 5m, 15m, 1h, 4h, 1d
- Partitioned by timeframe and symbol

### Task 21: Exchange Metadata
- Trading pairs, fee schedules, limits
- Updated daily

### Task 22: On-chain Events
- Transaction hash, from, to, value, token, block_number
- Indexed by block_number and token

### Task 23: Feature Store
- Feature definitions with versioning
- Compatible with Feast/Tecton

### Task 24: ML Training Data
- Train/validation/test split metadata
- Model version tracking

## Next Steps
Detailed schemas will be designed after Task 17 (database selection).
"""
    
    # Pipeline Guide (stub)
    pipeline_doc = """# Pipeline Development Guide

## Overview
ETL/ELT pipeline patterns for data ingestion and transformation.

**Status**: To be completed in Task 27-31

## Pipeline Types

### Ingestion Pipelines (Task 28-29)
- WebSocket real-time collectors
- REST API historical backfill
- Rate limit management

### Transformation Pipelines (Task 30)
- Data validation and cleaning
- Deduplication
- Schema standardization

### Feature Engineering (Task 30)
- Technical indicator calculation
- Feature versioning
- Quality validation

### Orchestration (Task 31)
- Prefect DAG definitions
- Task dependencies
- Error handling and retries

## Next Steps
Detailed pipeline patterns will be documented during implementation.
"""
    
    # Operations Runbook (stub)
    ops_doc = """# Operations Runbook

## Overview
Day-to-day operations guide for data infrastructure.

**Status**: To be completed in Task 32-45

## Operations

### Monitoring (Task 32)
- Data quality metrics
- Pipeline performance
- Alerting rules

### Backup & Recovery (Task 33)
- Backup procedures
- Point-in-time recovery
- Disaster recovery drills

### Access Control (Task 34)
- RBAC roles and permissions
- Audit logging
- User management

### Maintenance
- Data archival (Task 45)
- Schema migrations
- Performance tuning

## Next Steps
Detailed runbooks will be created as systems are deployed.
"""
    
    docs_to_create = [
        ("SCHEMA_DESIGN.md", schema_doc),
        ("PIPELINE_GUIDE.md", pipeline_doc),
        ("OPERATIONS_RUNBOOK.md", ops_doc)
    ]
    
    for filename, content in docs_to_create:
        path = os.path.join(docs_dir, filename)
        with open(path, 'w') as f:
            f.write(content)
        print(f"✅ Created: {path}")


def main():
    base_path = "data_infrastructure"
    
    print("=" * 70)
    print("  Creating Partitioned Structure & Missing Files")
    print("=" * 70)
    print()
    
    # 1. Create date partitions for last 7 days
    print("📅 Creating date-partitioned directories...")
    symbols = ["BTC-USDT", "ETH-USDT"]
    start_date = datetime(2025, 10, 28)
    partitions = create_date_partitions(base_path, symbols, start_date, days=7)
    print(f"   ✅ Created {len(partitions)} partitioned directories\n")
    
    # 2. Create snapshot manifests
    print("📋 Creating snapshot manifests...")
    create_snapshot_manifests(base_path)
    print()
    
    # 3. Create missing documentation
    print("📝 Creating missing documentation...")
    create_missing_docs(base_path)
    print()
    
    print("=" * 70)
    print("  ✅ Partitioned Structure Created Successfully!")
    print("=" * 70)


if __name__ == "__main__":
    main()
