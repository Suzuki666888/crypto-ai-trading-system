import pandas as pd
import numpy as np
from typing import Tuple

class VolumeBreakoutStrategy:
    def __init__(self, volume_threshold: float = 2.0, ma_period: int = 50):
        self.volume_threshold = volume_threshold
        self.ma_period = ma_period
        self.name = "Volume Breakout + MA Filter"
    
    def generate_signals(self, df: pd.DataFrame) -> Tuple[pd.Series, pd.Series]:
        long_entries = pd.Series(False, index=df.index)
        short_entries = pd.Series(False, index=df.index)
        
        volume_breakout = df['volume_ratio'] > self.volume_threshold
        
        price_above_ma = df['close'] > df[f'sma_{self.ma_period}']
        price_below_ma = df['close'] < df[f'sma_{self.ma_period}']
        
        rsi_oversold = df['rsi'] < 40
        rsi_overbought = df['rsi'] > 60
        
        long_entries = volume_breakout & price_above_ma & rsi_oversold
        short_entries = volume_breakout & price_below_ma & rsi_overbought
        
        return long_entries, short_entries
    
    def generate_positions(self, df: pd.DataFrame) -> pd.Series:
        long_entries, short_entries = self.generate_signals(df)
        
        positions = pd.Series(0.0, index=df.index)
        positions[long_entries] = 1.0
        positions[short_entries] = -1.0
        
        positions = positions.replace(0, np.nan).ffill().fillna(0)
        
        return positions

class MeanReversionStrategy:
    def __init__(self, bb_period: int = 20, bb_std: int = 2, rsi_period: int = 14):
        self.bb_period = bb_period
        self.bb_std = bb_std
        self.rsi_period = rsi_period
        self.name = "Bollinger Bands Mean Reversion"
    
    def generate_signals(self, df: pd.DataFrame) -> Tuple[pd.Series, pd.Series]:
        price_at_lower = df['close'] <= df['bb_lower']
        price_at_upper = df['close'] >= df['bb_upper']
        
        rsi_oversold = df['rsi'] < 30
        rsi_overbought = df['rsi'] > 70
        
        long_entries = price_at_lower & rsi_oversold
        short_entries = price_at_upper & rsi_overbought
        
        return long_entries, short_entries
    
    def generate_positions(self, df: pd.DataFrame) -> pd.Series:
        long_entries, short_entries = self.generate_signals(df)
        
        positions = pd.Series(0.0, index=df.index)
        positions[long_entries] = 1.0
        positions[short_entries] = -1.0
        
        positions = positions.replace(0, np.nan).ffill().fillna(0)
        
        return positions

class TrendFollowingStrategy:
    def __init__(self, fast_ma: int = 20, slow_ma: int = 50):
        self.fast_ma = fast_ma
        self.slow_ma = slow_ma
        self.name = "Dual Moving Average Crossover"
    
    def generate_signals(self, df: pd.DataFrame) -> Tuple[pd.Series, pd.Series]:
        ma_crossover_up = (df[f'ema_{self.fast_ma}'] > df[f'ema_{self.slow_ma}']) & \
                          (df[f'ema_{self.fast_ma}'].shift(1) <= df[f'ema_{self.slow_ma}'].shift(1))
        
        ma_crossover_down = (df[f'ema_{self.fast_ma}'] < df[f'ema_{self.slow_ma}']) & \
                            (df[f'ema_{self.fast_ma}'].shift(1) >= df[f'ema_{self.slow_ma}'].shift(1))
        
        long_entries = ma_crossover_up
        short_entries = ma_crossover_down
        
        return long_entries, short_entries
    
    def generate_positions(self, df: pd.DataFrame) -> pd.Series:
        long_entries, short_entries = self.generate_signals(df)
        
        positions = pd.Series(0.0, index=df.index)
        positions[long_entries] = 1.0
        positions[short_entries] = -1.0
        
        positions = positions.replace(0, np.nan).ffill().fillna(0)
        
        return positions
