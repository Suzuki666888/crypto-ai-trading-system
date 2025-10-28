# Snapshots Layer

## Purpose
Immutable point-in-time snapshots for model training reproducibility, backtesting validation, and compliance auditing.

## Snapshot Types

### 1. Training Snapshots
Complete datasets used for specific model training runs.

**Use Cases**:
- Reproduce model training exactly
- Debug model performance issues
- Compare model versions on identical data
- Audit training data for bias/leakage

**Contents**:
- Clean data (OHLCV, trades, orderbook)
- Engineered features (all versions used)
- Labels (target variables)
- Split indices (train/val/test)
- Metadata (symbols, date ranges, preprocessing config)

### 2. Backtesting Snapshots
Historical data frozen for strategy validation.

**Use Cases**:
- Consistent backtesting across strategy iterations
- Compare strategies on identical historical data
- Validate walk-forward analysis results
- Regulatory reporting (prove strategy performance)

**Contents**:
- Clean OHLCV data
- Orderbook snapshots (if used by strategy)
- Exchange metadata (fees, limits)
- Market events log (halts, maintenance)

### 3. Compliance Snapshots
Regulatory-required data preservation.

**Use Cases**:
- Audit trails for regulators
- Prove pre-trade risk checks
- Document order routing decisions
- Evidence for dispute resolution

**Contents**:
- All trades executed
- Order history with timestamps
- Risk check results
- System state at time of decisions

### 4. Emergency Snapshots
Pre-deployment state for rollback capability.

**Use Cases**:
- Rollback after failed deployment
- Compare pre/post-deployment behavior
- Root cause analysis of production issues
- Disaster recovery

**Contents**:
- Full system state (code, data, config)
- Model weights and hyperparameters
- Database state
- Environment configuration

## Directory Structure

```
snapshots/
├── training/
│   ├── train_20251028_lightgbm_v1/
│   │   ├── data/
│   │   │   ├── clean_trades.parquet
│   │   │   ├── clean_klines.parquet
│   │   │   └── features_v1.parquet
│   │   ├── splits/
│   │   │   ├── train_indices.parquet
│   │   │   ├── val_indices.parquet
│   │   │   └── test_indices.parquet
│   │   ├── labels/
│   │   │   └── target_returns.parquet
│   │   ├── metadata.yaml
│   │   ├── manifest.json
│   │   └── checksums.sha256
│   ├── train_20251027_xgboost_v2/
│   └── train_20251026_ensemble_v1/
├── backtesting/
│   ├── backtest_20251028_momentum_v3/
│   │   ├── data/
│   │   │   ├── BTC-USDT_klines_5m.parquet
│   │   │   ├── ETH-USDT_klines_5m.parquet
│   │   │   └── exchange_fees.parquet
│   │   ├── events/
│   │   │   └── market_events.parquet
│   │   ├── metadata.yaml
│   │   └── checksums.sha256
│   └── backtest_20251027_mean_reversion_v2/
├── compliance/
│   ├── monthly/
│   │   ├── 2025-10/
│   │   │   ├── trades/
│   │   │   ├── orders/
│   │   │   ├── risk_checks/
│   │   │   └── metadata.yaml
│   │   └── 2025-09/
│   └── regulatory_reports/
│       └── 2025_Q4_trading_report.parquet
└── emergency/
    ├── pre_deploy_20251028_12:00/
    │   ├── code_snapshot.tar.gz
    │   ├── database_dump.sql
    │   ├── model_weights/
    │   ├── config/
    │   └── metadata.yaml
    └── pre_deploy_20251027_18:30/
```

## Snapshot Metadata

### Training Snapshot Metadata
```yaml
# metadata.yaml
snapshot_id: train_20251028_lightgbm_v1
created_at: "2025-10-28T08:00:00Z"
purpose: lightgbm_model_training
model_type: lightgbm_classifier
model_version: v1.2.3

# Data configuration
data_sources:
  - type: clean_trades
    path: data_lake/clean/trades/
    date_range: ["2025-09-28", "2025-10-28"]
  - type: features
    path: data_lake/feature/v1/technical_indicators/
    version: v1
    date_range: ["2025-09-28", "2025-10-28"]

symbols:
  - BTC-USDT
  - ETH-USDT
  - SOL-USDT

# Temporal split
train_period: ["2025-09-28", "2025-10-21"]  # 24 days
validation_period: ["2025-10-21", "2025-10-25"]  # 4 days
test_period: ["2025-10-25", "2025-10-28"]  # 3 days

# Statistics
total_records: 1_234_567
train_records: 987_654
val_records: 164_609
test_records: 82_304

# Features
feature_count: 87
feature_version: v1
feature_names:
  - rsi_14
  - macd
  - bb_width
  # ... all 87 features

# Labels
label_type: forward_return_15m
label_threshold: 0.01  # 1% return
positive_samples: 45.2%
negative_samples: 54.8%

# Preprocessing
scaling: standard_scaler
fill_na_method: forward_fill
outlier_handling: clip_3_sigma

# Checksums
data_checksum: sha256:abc123...
feature_checksum: sha256:def456...
manifest_checksum: sha256:ghi789...

# Storage
storage_location: s3://crypto-snapshots/training/train_20251028_lightgbm_v1/
storage_size_gb: 12.5
compression: zstd

# Ownership
created_by: ml_engineer_alice
team: ml_team
tags: [lightgbm, momentum_strategy, production_candidate]
```

### Manifest File
```json
{
  "snapshot_id": "train_20251028_lightgbm_v1",
  "version": "1.0.0",
  "created_at": "2025-10-28T08:00:00Z",
  
  "files": [
    {
      "path": "data/clean_trades.parquet",
      "size_bytes": 1234567890,
      "checksum": "sha256:abc123...",
      "record_count": 987654,
      "columns": ["timestamp", "symbol", "price", "volume", "side"]
    },
    {
      "path": "data/features_v1.parquet",
      "size_bytes": 2345678901,
      "checksum": "sha256:def456...",
      "record_count": 987654,
      "columns": ["timestamp", "symbol", "rsi_14", "macd", "..."]
    },
    {
      "path": "splits/train_indices.parquet",
      "size_bytes": 12345678,
      "checksum": "sha256:ghi789...",
      "record_count": 987654
    }
  ],
  
  "total_size_bytes": 13456789012,
  "total_files": 8,
  
  "integrity_verified": true,
  "verification_timestamp": "2025-10-28T08:05:00Z"
}
```

## Snapshot Creation

### Automated Snapshot Creation
```python
def create_training_snapshot(config):
    """
    Create training snapshot with full reproducibility
    """
    snapshot_id = f"train_{date.today()}_{config['model_type']}_{config['version']}"
    output_dir = f"snapshots/training/{snapshot_id}/"
    
    # 1. Create directory structure
    os.makedirs(f"{output_dir}/data")
    os.makedirs(f"{output_dir}/splits")
    os.makedirs(f"{output_dir}/labels")
    
    # 2. Copy data files
    copy_data_files(
        source=config['data_sources'],
        destination=f"{output_dir}/data/",
        date_range=config['date_range']
    )
    
    # 3. Generate train/val/test splits
    splits = create_temporal_splits(
        data=load_data(f"{output_dir}/data/"),
        train_end=config['train_period'][1],
        val_end=config['validation_period'][1],
        test_end=config['test_period'][1]
    )
    
    save_splits(splits, f"{output_dir}/splits/")
    
    # 4. Generate labels
    labels = generate_labels(
        data=load_data(f"{output_dir}/data/"),
        target_type=config['label_type'],
        threshold=config['label_threshold']
    )
    
    save_labels(labels, f"{output_dir}/labels/")
    
    # 5. Calculate checksums
    checksums = calculate_checksums(output_dir)
    save_checksums(checksums, f"{output_dir}/checksums.sha256")
    
    # 6. Generate metadata
    metadata = {
        'snapshot_id': snapshot_id,
        'created_at': datetime.now().isoformat(),
        'purpose': config['purpose'],
        'data_sources': config['data_sources'],
        'symbols': config['symbols'],
        'train_period': config['train_period'],
        'validation_period': config['validation_period'],
        'test_period': config['test_period'],
        'total_records': len(load_data(f"{output_dir}/data/")),
        'feature_count': len(config['feature_names']),
        'checksums': checksums,
        'storage_location': f"s3://snapshots/training/{snapshot_id}/",
        'created_by': get_current_user(),
    }
    
    save_metadata(metadata, f"{output_dir}/metadata.yaml")
    
    # 7. Generate manifest
    manifest = generate_manifest(output_dir)
    save_manifest(manifest, f"{output_dir}/manifest.json")
    
    # 8. Upload to S3 (optional)
    if config.get('upload_to_s3', False):
        upload_to_s3(output_dir, metadata['storage_location'])
    
    # 9. Register snapshot in catalog
    register_snapshot(snapshot_id, metadata)
    
    return snapshot_id, metadata
```

### Manual Snapshot Creation
```bash
# Create training snapshot
python pipelines/snapshots/create_training_snapshot.py \
    --config configs/training_snapshot_config.yaml \
    --output data_lake/snapshots/training/

# Create backtesting snapshot
python pipelines/snapshots/create_backtest_snapshot.py \
    --strategy momentum_v3 \
    --start 2025-01-01 \
    --end 2025-10-28 \
    --symbols BTC-USDT,ETH-USDT \
    --output data_lake/snapshots/backtesting/
```

## Snapshot Validation

### Integrity Checks
```python
def validate_snapshot(snapshot_path):
    """
    Validate snapshot integrity
    """
    issues = []
    
    # 1. Check metadata exists
    metadata_path = f"{snapshot_path}/metadata.yaml"
    if not os.path.exists(metadata_path):
        issues.append("Missing metadata.yaml")
        return {'valid': False, 'issues': issues}
    
    metadata = load_yaml(metadata_path)
    
    # 2. Check manifest exists
    manifest_path = f"{snapshot_path}/manifest.json"
    if not os.path.exists(manifest_path):
        issues.append("Missing manifest.json")
    
    manifest = load_json(manifest_path)
    
    # 3. Verify all files in manifest exist
    for file_entry in manifest['files']:
        file_path = f"{snapshot_path}/{file_entry['path']}"
        if not os.path.exists(file_path):
            issues.append(f"Missing file: {file_entry['path']}")
            continue
        
        # 4. Verify file size
        actual_size = os.path.getsize(file_path)
        if actual_size != file_entry['size_bytes']:
            issues.append(
                f"Size mismatch for {file_entry['path']}: "
                f"expected {file_entry['size_bytes']}, got {actual_size}"
            )
        
        # 5. Verify checksum
        actual_checksum = calculate_sha256(file_path)
        if actual_checksum != file_entry['checksum']:
            issues.append(f"Checksum mismatch for {file_entry['path']}")
    
    # 6. Load data and verify record counts
    for file_entry in manifest['files']:
        if file_entry['path'].endswith('.parquet'):
            df = pd.read_parquet(f"{snapshot_path}/{file_entry['path']}")
            if len(df) != file_entry['record_count']:
                issues.append(
                    f"Record count mismatch for {file_entry['path']}: "
                    f"expected {file_entry['record_count']}, got {len(df)}"
                )
    
    return {
        'valid': len(issues) == 0,
        'issues': issues,
        'snapshot_id': metadata['snapshot_id'],
        'verified_at': datetime.now().isoformat()
    }
```

## Snapshot Recovery

### Load Snapshot for Training
```python
def load_training_snapshot(snapshot_id):
    """
    Load training snapshot for model training
    """
    snapshot_path = f"snapshots/training/{snapshot_id}/"
    
    # 1. Validate integrity
    validation = validate_snapshot(snapshot_path)
    if not validation['valid']:
        raise ValueError(f"Snapshot validation failed: {validation['issues']}")
    
    # 2. Load metadata
    metadata = load_yaml(f"{snapshot_path}/metadata.yaml")
    
    # 3. Load data
    data = {
        'features': pd.read_parquet(f"{snapshot_path}/data/features_v1.parquet"),
        'labels': pd.read_parquet(f"{snapshot_path}/labels/target_returns.parquet"),
        'train_idx': pd.read_parquet(f"{snapshot_path}/splits/train_indices.parquet"),
        'val_idx': pd.read_parquet(f"{snapshot_path}/splits/val_indices.parquet"),
        'test_idx': pd.read_parquet(f"{snapshot_path}/splits/test_indices.parquet"),
    }
    
    # 4. Return with metadata
    return {
        'data': data,
        'metadata': metadata,
        'snapshot_id': snapshot_id
    }
```

## Monitoring

### Snapshot Metrics
- **Creation Time**: Time to create snapshot
- **Storage Size**: Compressed size per snapshot
- **Validation Status**: Pass/fail rate
- **Access Frequency**: How often snapshots are loaded

### Alerts
- Snapshot creation failed
- Validation failed (integrity issue)
- Storage quota exceeded (>1TB total)
- Snapshot not accessed in 180 days (consider archiving)

## Retention Policy

| Snapshot Type | Hot (SSD) | Warm (HDD) | Cold (S3) | Total |
|---------------|-----------|------------|-----------|-------|
| Training | - | 180 days | Infinite | Infinite |
| Backtesting | - | 90 days | 1 year | 1 year |
| Compliance | - | 1 year | 7 years | 7 years |
| Emergency | - | 30 days | 90 days | 90 days |

## Operations

### Create Snapshot
```bash
python pipelines/snapshots/create_snapshot.py \
    --type training \
    --config configs/snapshot_config.yaml \
    --validate
```

### Validate Snapshot
```bash
python pipelines/snapshots/validate_snapshot.py \
    --snapshot-id train_20251028_lightgbm_v1 \
    --check-checksums \
    --check-data
```

### Archive Snapshot to S3
```bash
python pipelines/snapshots/archive_snapshot.py \
    --snapshot-id train_20251028_lightgbm_v1 \
    --destination s3://crypto-snapshots/ \
    --compression zstd \
    --delete-local
```

### Restore Snapshot from S3
```bash
python pipelines/snapshots/restore_snapshot.py \
    --snapshot-id train_20251028_lightgbm_v1 \
    --source s3://crypto-snapshots/ \
    --destination snapshots/training/ \
    --validate
```

## Best Practices

1. **Always Validate**: Check integrity after creation and before use
2. **Version Everything**: Include feature version, model version, code version
3. **Document Purpose**: Clear metadata about why snapshot was created
4. **Automate Creation**: Trigger snapshot creation on model training
5. **Test Recovery**: Periodically test snapshot restoration
6. **Clean Old Snapshots**: Archive or delete snapshots >180 days old
7. **Separate Concerns**: Keep training/backtesting/compliance snapshots separate
