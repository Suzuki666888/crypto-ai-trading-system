# Schema Design Guide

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
