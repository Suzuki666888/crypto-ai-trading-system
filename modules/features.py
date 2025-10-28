import pandas as pd
import numpy as np
from ta.trend import SMAIndicator, EMAIndicator, MACD, ADXIndicator, IchimokuIndicator
from ta.momentum import RSIIndicator, StochasticOscillator, WilliamsRIndicator, ROCIndicator
from ta.volume import VolumeWeightedAveragePrice, OnBalanceVolumeIndicator, MFIIndicator
from ta.volatility import BollingerBands, AverageTrueRange, KeltnerChannel
from ta.others import DailyReturnIndicator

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
    def add_stochastic(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        stoch = StochasticOscillator(high=df['high'], low=df['low'], close=df['close'], window=period)
        df['stoch_k'] = stoch.stoch()
        df['stoch_d'] = stoch.stoch_signal()
        return df
    
    @staticmethod
    def add_vwap(df: pd.DataFrame) -> pd.DataFrame:
        if 'volume' in df.columns:
            vwap = VolumeWeightedAveragePrice(high=df['high'], low=df['low'], close=df['close'], volume=df['volume'])
            df['vwap'] = vwap.volume_weighted_average_price()
        return df
    
    @staticmethod
    def add_adx(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        adx = ADXIndicator(high=df['high'], low=df['low'], close=df['close'], window=period)
        df['adx'] = adx.adx()
        df['adx_pos'] = adx.adx_pos()
        df['adx_neg'] = adx.adx_neg()
        return df
    
    @staticmethod
    def add_williams_r(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        williams = WilliamsRIndicator(high=df['high'], low=df['low'], close=df['close'], lbp=period)
        df['williams_r'] = williams.williams_r()
        return df
    
    @staticmethod
    def add_mfi(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        if 'volume' in df.columns:
            mfi = MFIIndicator(high=df['high'], low=df['low'], close=df['close'], volume=df['volume'], window=period)
            df['mfi'] = mfi.money_flow_index()
        return df
    
    @staticmethod
    def add_keltner_channel(df: pd.DataFrame, period: int = 20) -> pd.DataFrame:
        keltner = KeltnerChannel(high=df['high'], low=df['low'], close=df['close'], window=period)
        df['keltner_upper'] = keltner.keltner_channel_hband()
        df['keltner_middle'] = keltner.keltner_channel_mband()
        df['keltner_lower'] = keltner.keltner_channel_lband()
        return df
    
    @staticmethod
    def add_roc(df: pd.DataFrame, period: int = 12) -> pd.DataFrame:
        roc = ROCIndicator(close=df['close'], window=period)
        df['roc'] = roc.roc()
        return df
    
    @staticmethod
    def add_ichimoku(df: pd.DataFrame) -> pd.DataFrame:
        ichimoku = IchimokuIndicator(high=df['high'], low=df['low'])
        df['ichimoku_a'] = ichimoku.ichimoku_a()
        df['ichimoku_b'] = ichimoku.ichimoku_b()
        df['ichimoku_base'] = ichimoku.ichimoku_base_line()
        df['ichimoku_conversion'] = ichimoku.ichimoku_conversion_line()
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
        df = FeatureEngineering.add_stochastic(df)
        df = FeatureEngineering.add_vwap(df)
        df = FeatureEngineering.add_adx(df)
        df = FeatureEngineering.add_williams_r(df)
        df = FeatureEngineering.add_mfi(df)
        df = FeatureEngineering.add_keltner_channel(df)
        df = FeatureEngineering.add_roc(df)
        df = FeatureEngineering.add_ichimoku(df)
        
        df = df.bfill().fillna(0)
        
        return df
