import pandas as pd
import numpy as np
from ta.trend import SMAIndicator, EMAIndicator, MACD
from ta.momentum import RSIIndicator, StochasticOscillator
from ta.volume import VolumeWeightedAveragePrice, OnBalanceVolumeIndicator
from ta.volatility import BollingerBands, AverageTrueRange

class FeatureEngineering:
    @staticmethod
    def add_moving_averages(df: pd.DataFrame, periods: list = [10, 20, 50, 200]) -> pd.DataFrame:
        for period in periods:
            df[f'sma_{period}'] = SMAIndicator(close=df['close'], window=period).sma_indicator()
            df[f'ema_{period}'] = EMAIndicator(close=df['close'], window=period).ema_indicator()
        return df
    
    @staticmethod
    def add_rsi(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        df['rsi'] = RSIIndicator(close=df['close'], window=period).rsi()
        return df
    
    @staticmethod
    def add_macd(df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
        macd = MACD(close=df['close'], window_fast=fast, window_slow=slow, window_sign=signal)
        df['macd'] = macd.macd()
        df['macd_signal'] = macd.macd_signal()
        df['macd_diff'] = macd.macd_diff()
        return df
    
    @staticmethod
    def add_bollinger_bands(df: pd.DataFrame, period: int = 20, std: int = 2) -> pd.DataFrame:
        bb = BollingerBands(close=df['close'], window=period, window_dev=std)
        df['bb_upper'] = bb.bollinger_hband()
        df['bb_middle'] = bb.bollinger_mavg()
        df['bb_lower'] = bb.bollinger_lband()
        df['bb_width'] = (df['bb_upper'] - df['bb_lower']) / df['bb_middle']
        return df
    
    @staticmethod
    def add_volume_features(df: pd.DataFrame) -> pd.DataFrame:
        df['volume_sma_20'] = df['volume'].rolling(window=20).mean()
        df['volume_ratio'] = df['volume'] / df['volume_sma_20']
        
        df['obv'] = OnBalanceVolumeIndicator(close=df['close'], volume=df['volume']).on_balance_volume()
        
        return df
    
    @staticmethod
    def add_atr(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        df['atr'] = AverageTrueRange(high=df['high'], low=df['low'], close=df['close'], window=period).average_true_range()
        return df
    
    @staticmethod
    def add_price_changes(df: pd.DataFrame) -> pd.DataFrame:
        df['returns'] = df['close'].pct_change()
        df['log_returns'] = np.log(df['close'] / df['close'].shift(1))
        df['price_change_1d'] = df['close'].pct_change(periods=1)
        df['price_change_7d'] = df['close'].pct_change(periods=7)
        return df
    
    @staticmethod
    def add_all_features(df: pd.DataFrame) -> pd.DataFrame:
        df = FeatureEngineering.add_moving_averages(df)
        df = FeatureEngineering.add_rsi(df)
        df = FeatureEngineering.add_macd(df)
        df = FeatureEngineering.add_bollinger_bands(df)
        df = FeatureEngineering.add_volume_features(df)
        df = FeatureEngineering.add_atr(df)
        df = FeatureEngineering.add_price_changes(df)
        
        df = df.bfill().fillna(0)
        
        return df
