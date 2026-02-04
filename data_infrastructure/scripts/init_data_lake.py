#!/usr/bin/env python3
"""
Initialize Data Lake Directory Structure

Creates the complete 4-layer data lake architecture with all necessary
subdirectories for raw, clean, feature, and snapshot layers.
"""

import os
import sys
from pathlib import Path
from datetime import datetime


def create_directory_structure(base_path="data_infrastructure/data_lake"):
    """Create complete data lake directory structure"""
    
    print("🚀 Initializing Data Lake Directory Structure...")
    print(f"📁 Base path: {base_path}\n")
    
    directories = [
        # Raw Layer
        "raw/exchanges/binance/trades",
        "raw/exchanges/binance/orderbook",
        "raw/exchanges/binance/kline/1m",
        "raw/exchanges/binance/kline/5m",
        "raw/exchanges/binance/kline/15m",
        "raw/exchanges/binance/kline/1h",
        "raw/exchanges/binance/kline/4h",
        "raw/exchanges/binance/kline/1d",
        "raw/exchanges/okx/trades",
        "raw/exchanges/okx/orderbook",
        "raw/exchanges/okx/kline",
        "raw/exchanges/bybit/trades",
        "raw/exchanges/bybit/orderbook",
        "raw/exchanges/bybit/kline",
        "raw/onchain/glassnode",
        "raw/onchain/nansen",
        "raw/metadata/exchange_info",
        
        # Clean Layer
        "clean/trades/BTC-USDT",
        "clean/trades/ETH-USDT",
        "clean/trades/SOL-USDT",
        "clean/orderbook_snapshots/L2/BTC-USDT",
        "clean/orderbook_snapshots/L2/ETH-USDT",
        "clean/orderbook_snapshots/L3/BTC-USDT",
        "clean/klines/1m/BTC-USDT",
        "clean/klines/5m/BTC-USDT",
        "clean/klines/15m/BTC-USDT",
        "clean/klines/1h/BTC-USDT",
        "clean/klines/4h/BTC-USDT",
        "clean/klines/1d/BTC-USDT",
        "clean/klines/1m/ETH-USDT",
        "clean/klines/5m/ETH-USDT",
        "clean/onchain_metrics/BTC",
        "clean/onchain_metrics/ETH",
        "clean/onchain_metrics/aggregated",
        "clean/metadata/symbols",
        "clean/metadata/exchanges",
        
        # Feature Layer
        "feature/v1/technical_indicators/BTC-USDT/metadata",
        "feature/v1/technical_indicators/ETH-USDT/metadata",
        "feature/v1/microstructure/BTC-USDT",
        "feature/v1/microstructure/ETH-USDT",
        "feature/v1/statistical/BTC-USDT",
        "feature/v1/statistical/ETH-USDT",
        "feature/v1/time_features",
        "feature/v1/cross_asset/correlations",
        "feature/v1/onchain/BTC",
        "feature/v1/onchain/ETH",
        "feature/v2",  # Placeholder for future version
        "feature/feature_importance",
        
        # Snapshots Layer
        "snapshots/training",
        "snapshots/backtesting",
        "snapshots/compliance/monthly",
        "snapshots/compliance/regulatory_reports",
        "snapshots/emergency",
    ]
    
    created_count = 0
    skipped_count = 0
    
    for directory in directories:
        full_path = os.path.join(base_path, directory)
        if not os.path.exists(full_path):
            os.makedirs(full_path, exist_ok=True)
            print(f"✅ Created: {full_path}")
            created_count += 1
        else:
            print(f"⏭️  Skipped: {full_path} (already exists)")
            skipped_count += 1
    
    print(f"\n📊 Summary:")
    print(f"   • Created: {created_count} directories")
    print(f"   • Skipped: {skipped_count} directories (already existed)")
    print(f"   • Total: {len(directories)} directories")
    
    return created_count, skipped_count


def create_placeholder_files(base_path="data_infrastructure/data_lake"):
    """Create .gitkeep files to preserve empty directories in git"""
    
    print("\n📝 Creating .gitkeep placeholder files...")
    
    gitkeep_count = 0
    
    for root, dirs, files in os.walk(base_path):
        # Only create .gitkeep in leaf directories (directories with no subdirectories)
        if not dirs and not files:
            gitkeep_path = os.path.join(root, ".gitkeep")
            with open(gitkeep_path, 'w') as f:
                f.write("# This file ensures the directory is tracked by git\n")
            print(f"   ✅ Created: {gitkeep_path}")
            gitkeep_count += 1
    
    print(f"   • Created {gitkeep_count} .gitkeep files")
    
    return gitkeep_count


def create_feature_registry(base_path="data_infrastructure/data_lake"):
    """Create initial feature registry YAML file"""
    
    print("\n📋 Creating feature registry...")
    
    registry_path = os.path.join(base_path, "feature/feature_registry.yaml")
    
    registry_content = """# Feature Registry
# Central catalog of all features with metadata

version: v1
last_updated: {date}

feature_groups:
  technical_indicators:
    description: "Technical analysis indicators (trend, momentum, volatility)"
    owner: quant_team
    
  microstructure:
    description: "Market microstructure features (orderbook, spread, depth)"
    owner: ml_team
    
  statistical:
    description: "Statistical features (returns, volatility, correlations)"
    owner: ml_team
    
  time_features:
    description: "Time-based features (hour, day, session indicators)"
    owner: data_team
    
  cross_asset:
    description: "Cross-asset features (correlations, ratios)"
    owner: quant_team
    
  onchain:
    description: "On-chain metrics (network activity, flows)"
    owner: data_team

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
    created_at: "{date}"
    tags: [overbought, oversold, momentum]
    
  - name: macd
    version: v1
    type: technical_indicator
    category: trend
    data_type: float64
    valid_range: [-1000, 1000]
    calculation_window: 26_periods
    dependencies:
      - close_price
    description: "MACD (Moving Average Convergence Divergence)"
    formula: "MACD = EMA(12) - EMA(26)"
    owner: quant_team
    created_at: "{date}"
    tags: [trend, momentum]
    
  - name: bb_width
    version: v1
    type: technical_indicator
    category: volatility
    data_type: float64
    valid_range: [0, 1]
    calculation_window: 20_periods
    dependencies:
      - close_price
    description: "Bollinger Bands Width (normalized)"
    formula: "(bb_upper - bb_lower) / bb_middle"
    owner: quant_team
    created_at: "{date}"
    tags: [volatility, bollinger]
    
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
    created_at: "{date}"
    tags: [orderbook, liquidity, imbalance]

# Add more features here as they are developed
""".format(date=datetime.now().strftime("%Y-%m-%d"))
    
    with open(registry_path, 'w') as f:
        f.write(registry_content)
    
    print(f"   ✅ Created: {registry_path}")
    
    return registry_path


def verify_structure(base_path="data_infrastructure/data_lake"):
    """Verify the created structure"""
    
    print("\n🔍 Verifying directory structure...")
    
    expected_layers = ['raw', 'clean', 'feature', 'snapshots']
    
    for layer in expected_layers:
        layer_path = os.path.join(base_path, layer)
        if os.path.exists(layer_path):
            subdir_count = sum(1 for _ in Path(layer_path).rglob('*') if _.is_dir())
            file_count = sum(1 for _ in Path(layer_path).rglob('*') if _.is_file())
            print(f"   ✅ {layer:15s}: {subdir_count:3d} directories, {file_count:3d} files")
        else:
            print(f"   ❌ {layer:15s}: MISSING!")
            return False
    
    print("\n✅ Data lake structure verified successfully!")
    return True


def main():
    """Main function"""
    
    print("=" * 70)
    print("  DATA LAKE INITIALIZATION SCRIPT")
    print("  Enterprise-grade crypto trading data infrastructure")
    print("=" * 70)
    print()
    
    # Get base path from command line or use default
    base_path = sys.argv[1] if len(sys.argv) > 1 else "data_infrastructure/data_lake"
    
    # Create directory structure
    created, skipped = create_directory_structure(base_path)
    
    # Create .gitkeep files
    gitkeep_count = create_placeholder_files(base_path)
    
    # Create feature registry
    registry_path = create_feature_registry(base_path)
    
    # Verify structure
    success = verify_structure(base_path)
    
    print("\n" + "=" * 70)
    if success:
        print("  ✅ DATA LAKE INITIALIZATION COMPLETE!")
        print(f"  📁 Location: {os.path.abspath(base_path)}")
        print("\n  Next steps:")
        print("    1. Review the layer-specific README files")
        print("    2. Configure time-series database (Task 17)")
        print("    3. Design table schemas (Tasks 18-24)")
        print("    4. Set up ingestion pipelines (Tasks 28-29)")
    else:
        print("  ❌ INITIALIZATION FAILED - Please check errors above")
    print("=" * 70)
    print()
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
