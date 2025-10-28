import ccxt
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Optional, Dict, List
import time

class DataFetcher:
    def __init__(self):
        self.exchanges = {
            'binance': ccxt.binance(),
            'okx': ccxt.okx(),
            'bybit': ccxt.bybit()
        }
        
    def fetch_ohlcv(self, exchange_name: str, symbol: str, timeframe: str = '1h', 
                    since: Optional[datetime] = None, limit: int = 500) -> pd.DataFrame:
        if exchange_name not in self.exchanges:
            raise ValueError(f"Exchange {exchange_name} not supported")
        
        exchange = self.exchanges[exchange_name]
        
        if since is None:
            since = datetime.now() - timedelta(days=365)
        
        since_ts = int(since.timestamp() * 1000)
        
        try:
            ohlcv = exchange.fetch_ohlcv(symbol, timeframe, since=since_ts, limit=limit)
            
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            
            return df
        except Exception as e:
            raise Exception(f"Error fetching data from {exchange_name}: {str(e)}")
    
    def fetch_multiple_symbols(self, exchange_name: str, symbols: List[str], 
                               timeframe: str = '1h', since: Optional[datetime] = None) -> Dict[str, pd.DataFrame]:
        if exchange_name not in self.exchanges:
            return {}
        
        exchange = self.exchanges[exchange_name]
        data = {}
        
        for symbol in symbols:
            try:
                df = self.fetch_ohlcv(exchange_name, symbol, timeframe, since)
                data[symbol] = df
                time.sleep(exchange.rateLimit / 1000)
            except Exception as e:
                print(f"Error fetching {symbol}: {str(e)}")
                continue
        
        return data
    
    def get_available_symbols(self, exchange_name: str) -> List[str]:
        if exchange_name not in self.exchanges:
            return []
        
        try:
            exchange = self.exchanges[exchange_name]
            markets = exchange.load_markets()
            return list(markets.keys())
        except:
            return []
