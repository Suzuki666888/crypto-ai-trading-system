import ccxt
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Optional, Dict, List
import time

class DataFetcher:
    def __init__(self, use_yfinance: bool = True, api_config=None):
        """
        Initialize DataFetcher
        
        Args:
            use_yfinance: If True, use yfinance as primary data source (no API key needed)
            api_config: APIConfigManager instance for exchange API credentials (optional)
        """
        self.use_yfinance = use_yfinance
        self.api_config = api_config
        self.exchanges = {}
        
        # Initialize CCXT exchanges only if API config is provided
        if api_config:
            for exchange_name in ['binance', 'okx', 'bybit']:
                exchange_instance = api_config.get_ccxt_exchange(exchange_name)
                if exchange_instance:
                    self.exchanges[exchange_name] = exchange_instance
    
    def _convert_symbol_to_yfinance(self, symbol: str) -> str:
        """
        Convert exchange symbol format to yfinance format
        Examples: BTC/USDT -> BTC-USD, ETH/USDT -> ETH-USD
        """
        if '/' in symbol:
            base, quote = symbol.split('/')
            if quote in ['USDT', 'BUSD', 'USD']:
                return f"{base}-USD"
        return symbol
    
    def _convert_timeframe_to_yfinance(self, timeframe: str) -> str:
        """Convert CCXT timeframe to yfinance interval"""
        mapping = {
            '1m': '1m', '5m': '5m', '15m': '15m', '30m': '30m',
            '1h': '1h', '4h': '4h', '1d': '1d', '1w': '1wk', '1M': '1mo'
        }
        return mapping.get(timeframe, '1h')
    
    def fetch_ohlcv(self, exchange_name: str, symbol: str, timeframe: str = '1h', 
                    since: Optional[datetime] = None, limit: int = 500) -> pd.DataFrame:
        """
        Fetch OHLCV data from yfinance or exchange APIs
        
        Args:
            exchange_name: Exchange name (ignored if use_yfinance=True)
            symbol: Trading pair symbol (e.g., 'BTC/USDT' or 'BTC-USD')
            timeframe: Candle timeframe (e.g., '1h', '1d')
            since: Start datetime
            limit: Maximum number of candles
            
        Returns:
            DataFrame with OHLCV data
        """
        if self.use_yfinance:
            return self._fetch_from_yfinance(symbol, timeframe, since, limit)
        else:
            return self._fetch_from_ccxt(exchange_name, symbol, timeframe, since, limit)
    
    def _fetch_from_yfinance(self, symbol: str, timeframe: str, 
                            since: Optional[datetime], limit: int) -> pd.DataFrame:
        """
        Fetch data from yfinance (Yahoo Finance)
        
        Note: Yahoo Finance has limitations on historical data based on interval:
        - 1m: max 7 days
        - 5m, 15m, 30m: max 60 days  
        - 1h: max 730 days
        - 1d, 1w, 1mo: unlimited
        """
        try:
            yf_symbol = self._convert_symbol_to_yfinance(symbol)
            yf_interval = self._convert_timeframe_to_yfinance(timeframe)
            
            # Use yfinance's period parameter (more reliable than start_date)
            period = self._get_yfinance_period(timeframe, limit, since)
            
            ticker = yf.Ticker(yf_symbol)
            
            # Use period or start/end based on timeframe limitations
            if since and self._should_use_date_range(timeframe):
                # For longer timeframes, use start date if provided
                df = ticker.history(start=since, interval=yf_interval)
            else:
                # For shorter timeframes, use period to avoid limitations
                df = ticker.history(period=period, interval=yf_interval)
            
            if df.empty:
                raise Exception(f"No data returned for {yf_symbol} (interval: {yf_interval}, period: {period})")
            
            # Standardize column names
            df = df.rename(columns={
                'Open': 'open', 'High': 'high', 'Low': 'low', 
                'Close': 'close', 'Volume': 'volume'
            })
            
            # Keep only OHLCV columns
            df = df[['open', 'high', 'low', 'close', 'volume']]
            
            # Apply limit
            if len(df) > limit:
                df = df.tail(limit)
            
            return df
        except Exception as e:
            raise Exception(f"Error fetching data from yfinance for {symbol}: {str(e)}")
    
    def _fetch_from_ccxt(self, exchange_name: str, symbol: str, 
                        timeframe: str, since: Optional[datetime], limit: int) -> pd.DataFrame:
        """Fetch data from CCXT exchange APIs"""
        if exchange_name not in self.exchanges:
            raise ValueError(f"Exchange {exchange_name} not configured")
        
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
    
    def _get_yfinance_period(self, timeframe: str, limit: int, since: Optional[datetime]) -> str:
        """
        Get appropriate yfinance period string based on timeframe and limit
        Respects Yahoo Finance limitations for each interval
        
        Returns: period string like "7d", "60d", "1y", "max"
        """
        # Yahoo Finance limitations
        max_limits = {
            '1m': 7,      # 1 minute: max 7 days
            '5m': 60,     # 5 minutes: max 60 days
            '15m': 60,    # 15 minutes: max 60 days
            '30m': 60,    # 30 minutes: max 60 days
            '1h': 730,    # 1 hour: max 730 days (2 years)
            '4h': 730,    # 4 hours: max 730 days
            '1d': 5000,   # 1 day: effectively unlimited
            '1w': 5000,   # 1 week: effectively unlimited
            '1M': 5000    # 1 month: effectively unlimited
        }
        
        # Calculate needed days based on limit
        candles_per_day = {
            '1m': 60 * 24, '5m': 12 * 24, '15m': 4 * 24, '30m': 2 * 24,
            '1h': 24, '4h': 6, '1d': 1, '1w': 1/7, '1M': 1/30
        }
        
        needed_days = limit / candles_per_day.get(timeframe, 24)
        max_days = max_limits.get(timeframe, 730)
        
        # Limit to Yahoo Finance max
        requested_days = min(int(needed_days * 1.1), max_days)  # Add 10% buffer
        
        # Convert to period string
        if requested_days <= 5:
            return "5d"
        elif requested_days <= 7:
            return "7d"
        elif requested_days <= 30:
            return "1mo"
        elif requested_days <= 60:
            return "2mo"
        elif requested_days <= 90:
            return "3mo"
        elif requested_days <= 180:
            return "6mo"
        elif requested_days <= 365:
            return "1y"
        elif requested_days <= 730:
            return "2y"
        elif requested_days <= 1825:
            return "5y"
        else:
            return "max"
    
    def _should_use_date_range(self, timeframe: str) -> bool:
        """Check if timeframe supports custom date ranges"""
        # Only use date range for daily/weekly/monthly data
        return timeframe in ['1d', '1w', '1M']
    
    def fetch_multiple_symbols(self, exchange_name: str, symbols: List[str], 
                               timeframe: str = '1h', since: Optional[datetime] = None) -> Dict[str, pd.DataFrame]:
        """
        Fetch data for multiple symbols
        
        Args:
            exchange_name: Exchange name (ignored if use_yfinance=True)
            symbols: List of trading pairs
            timeframe: Candle timeframe
            since: Start datetime
            
        Returns:
            Dictionary mapping symbol to DataFrame
        """
        data = {}
        
        for symbol in symbols:
            try:
                df = self.fetch_ohlcv(exchange_name, symbol, timeframe, since)
                data[symbol] = df
                # Rate limiting
                if not self.use_yfinance and exchange_name in self.exchanges:
                    time.sleep(self.exchanges[exchange_name].rateLimit / 1000)
                else:
                    time.sleep(0.5)  # Small delay for yfinance
            except Exception as e:
                print(f"Error fetching {symbol}: {str(e)}")
                continue
        
        return data
    
    def get_available_symbols(self, exchange_name: str = 'yfinance') -> List[str]:
        """
        Get list of available trading symbols
        
        Args:
            exchange_name: Exchange name or 'yfinance'
            
        Returns:
            List of available symbols
        """
        if self.use_yfinance or exchange_name == 'yfinance':
            # Popular crypto symbols available on Yahoo Finance
            return [
                'BTC-USD', 'ETH-USD', 'BNB-USD', 'XRP-USD', 'ADA-USD',
                'SOL-USD', 'DOGE-USD', 'DOT-USD', 'MATIC-USD', 'LTC-USD',
                'AVAX-USD', 'LINK-USD', 'UNI-USD', 'ATOM-USD', 'XLM-USD',
                'ALGO-USD', 'VET-USD', 'FIL-USD', 'TRX-USD', 'ETC-USD'
            ]
        
        if exchange_name not in self.exchanges:
            return []
        
        try:
            exchange = self.exchanges[exchange_name]
            markets = exchange.load_markets()
            return list(markets.keys())
        except:
            return []
    
    def get_current_price(self, symbol: str) -> Optional[float]:
        """
        Get current price for a symbol
        
        Args:
            symbol: Trading pair symbol
            
        Returns:
            Current price or None if error
        """
        try:
            if self.use_yfinance:
                yf_symbol = self._convert_symbol_to_yfinance(symbol)
                ticker = yf.Ticker(yf_symbol)
                data = ticker.history(period='1d', interval='1m')
                if not data.empty:
                    return float(data['Close'].iloc[-1])
            return None
        except:
            return None
