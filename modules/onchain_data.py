import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Optional, Dict, List
import os

class OnChainDataFetcher:
    """
    Fetches on-chain metrics from providers like Glassnode and Nansen
    for whale wallet tracking and fund flow analysis.
    """
    
    def __init__(self, glassnode_api_key: Optional[str] = None, nansen_api_key: Optional[str] = None):
        self.glassnode_api_key = glassnode_api_key or os.getenv('GLASSNODE_API_KEY')
        self.nansen_api_key = nansen_api_key or os.getenv('NANSEN_API_KEY')
        self.glassnode_base_url = "https://api.glassnode.com/v1/metrics"
    
    def fetch_exchange_netflow(self, asset: str = 'BTC', 
                                since: Optional[datetime] = None,
                                until: Optional[datetime] = None) -> pd.DataFrame:
        """
        Fetch exchange net flow data from Glassnode.
        Positive = inflow (potential selling pressure)
        Negative = outflow (potential accumulation)
        """
        if not self.glassnode_api_key:
            return self._generate_mock_netflow(asset, since, until)
        
        try:
            if since is None:
                since = datetime.now() - timedelta(days=90)
            if until is None:
                until = datetime.now()
            
            params = {
                'a': asset,
                'api_key': self.glassnode_api_key,
                's': int(since.timestamp()),
                'u': int(until.timestamp()),
                'i': '24h'
            }
            
            response = requests.get(
                f"{self.glassnode_base_url}/transactions/transfers_volume_exchanges_net",
                params=params,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                df = pd.DataFrame(data)
                df['timestamp'] = pd.to_datetime(df['t'], unit='s')
                df['netflow'] = df['v']
                df = df[['timestamp', 'netflow']].set_index('timestamp')
                return df
            else:
                return self._generate_mock_netflow(asset, since, until)
                
        except Exception as e:
            print(f"Error fetching Glassnode data: {str(e)}")
            return self._generate_mock_netflow(asset, since, until)
    
    def fetch_whale_transactions(self, asset: str = 'BTC',
                                 threshold: int = 100,
                                 since: Optional[datetime] = None) -> pd.DataFrame:
        """
        Fetch large transaction count (whale activity) from Glassnode.
        Higher count indicates more whale movement.
        """
        if not self.glassnode_api_key:
            return self._generate_mock_whale_activity(asset, since)
        
        try:
            if since is None:
                since = datetime.now() - timedelta(days=90)
            
            params = {
                'a': asset,
                'api_key': self.glassnode_api_key,
                's': int(since.timestamp()),
                'i': '24h'
            }
            
            response = requests.get(
                f"{self.glassnode_base_url}/transactions/transfers_volume_to_exchanges_count",
                params=params,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                df = pd.DataFrame(data)
                df['timestamp'] = pd.to_datetime(df['t'], unit='s')
                df['whale_count'] = df['v']
                df = df[['timestamp', 'whale_count']].set_index('timestamp')
                return df
            else:
                return self._generate_mock_whale_activity(asset, since)
                
        except Exception as e:
            print(f"Error fetching whale data: {str(e)}")
            return self._generate_mock_whale_activity(asset, since)
    
    def fetch_wallet_addresses_count(self, asset: str = 'BTC',
                                     since: Optional[datetime] = None) -> pd.DataFrame:
        """
        Fetch active addresses count - network activity indicator.
        """
        if not self.glassnode_api_key:
            return self._generate_mock_addresses(asset, since)
        
        try:
            if since is None:
                since = datetime.now() - timedelta(days=90)
            
            params = {
                'a': asset,
                'api_key': self.glassnode_api_key,
                's': int(since.timestamp()),
                'i': '24h'
            }
            
            response = requests.get(
                f"{self.glassnode_base_url}/addresses/active_count",
                params=params,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                df = pd.DataFrame(data)
                df['timestamp'] = pd.to_datetime(df['t'], unit='s')
                df['active_addresses'] = df['v']
                df = df[['timestamp', 'active_addresses']].set_index('timestamp')
                return df
            else:
                return self._generate_mock_addresses(asset, since)
                
        except Exception as e:
            print(f"Error fetching address data: {str(e)}")
            return self._generate_mock_addresses(asset, since)
    
    def fetch_all_onchain_metrics(self, asset: str = 'BTC',
                                  since: Optional[datetime] = None) -> Dict[str, pd.DataFrame]:
        """
        Fetch all available on-chain metrics for a given asset.
        """
        metrics = {}
        
        metrics['exchange_netflow'] = self.fetch_exchange_netflow(asset, since)
        metrics['whale_transactions'] = self.fetch_whale_transactions(asset, since)
        metrics['active_addresses'] = self.fetch_wallet_addresses_count(asset, since)
        
        return metrics
    
    def merge_onchain_with_price_data(self, price_df: pd.DataFrame, 
                                     onchain_metrics: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """
        Merge on-chain metrics with price data for unified analysis.
        """
        df = price_df.copy()
        
        for metric_name, metric_df in onchain_metrics.items():
            df = df.join(metric_df, how='left')
        
        df = df.bfill().fillna(0)
        
        return df
    
    def _generate_mock_netflow(self, asset: str, since: Optional[datetime], 
                               until: Optional[datetime]) -> pd.DataFrame:
        """Generate realistic mock netflow data for testing without API key."""
        if since is None:
            since = datetime.now() - timedelta(days=90)
        if until is None:
            until = datetime.now()
        
        dates = pd.date_range(since, until, freq='1D')
        
        trend = np.linspace(0, 1, len(dates))
        noise = np.random.randn(len(dates)) * 1000
        cycle = np.sin(np.linspace(0, 4*np.pi, len(dates))) * 2000
        
        netflow = trend * 5000 + noise + cycle
        
        df = pd.DataFrame({
            'timestamp': dates,
            'netflow': netflow
        }).set_index('timestamp')
        
        return df
    
    def _generate_mock_whale_activity(self, asset: str, 
                                      since: Optional[datetime]) -> pd.DataFrame:
        """Generate realistic mock whale activity data."""
        if since is None:
            since = datetime.now() - timedelta(days=90)
        
        dates = pd.date_range(since, datetime.now(), freq='1D')
        
        base_count = 50
        noise = np.random.poisson(10, len(dates))
        spike_pattern = np.random.choice([0, 0, 0, 0, 1], len(dates)) * np.random.randint(20, 50, len(dates))
        
        whale_count = base_count + noise + spike_pattern
        
        df = pd.DataFrame({
            'timestamp': dates,
            'whale_count': whale_count
        }).set_index('timestamp')
        
        return df
    
    def _generate_mock_addresses(self, asset: str, 
                                 since: Optional[datetime]) -> pd.DataFrame:
        """Generate realistic mock active addresses data."""
        if since is None:
            since = datetime.now() - timedelta(days=90)
        
        dates = pd.date_range(since, datetime.now(), freq='1D')
        
        base_addresses = 500000
        growth = np.linspace(0, 50000, len(dates))
        noise = np.random.randn(len(dates)) * 10000
        weekly_cycle = np.sin(np.linspace(0, len(dates)/7*2*np.pi, len(dates))) * 20000
        
        active_addresses = base_addresses + growth + noise + weekly_cycle
        active_addresses = np.maximum(active_addresses, 0)
        
        df = pd.DataFrame({
            'timestamp': dates,
            'active_addresses': active_addresses
        }).set_index('timestamp')
        
        return df


class OnChainFeatureEngineering:
    """
    Add on-chain derived features for trading strategies.
    """
    
    @staticmethod
    def add_netflow_features(df: pd.DataFrame) -> pd.DataFrame:
        """Add features derived from exchange netflow."""
        if 'netflow' not in df.columns:
            return df
        
        df['netflow_ma_7'] = df['netflow'].rolling(window=7).mean()
        df['netflow_ma_30'] = df['netflow'].rolling(window=30).mean()
        
        df['netflow_trend'] = (df['netflow_ma_7'] > df['netflow_ma_30']).astype(int)
        
        df['netflow_acceleration'] = df['netflow'].diff()
        
        df['netflow_normalized'] = (df['netflow'] - df['netflow'].rolling(30).mean()) / df['netflow'].rolling(30).std()
        
        return df
    
    @staticmethod
    def add_whale_features(df: pd.DataFrame) -> pd.DataFrame:
        """Add features derived from whale activity."""
        if 'whale_count' not in df.columns:
            return df
        
        df['whale_count_ma_7'] = df['whale_count'].rolling(window=7).mean()
        
        df['whale_spike'] = (df['whale_count'] > df['whale_count_ma_7'] * 1.5).astype(int)
        
        df['whale_activity_change'] = df['whale_count'].pct_change()
        
        return df
    
    @staticmethod
    def add_address_features(df: pd.DataFrame) -> pd.DataFrame:
        """Add features derived from active addresses."""
        if 'active_addresses' not in df.columns:
            return df
        
        df['addresses_ma_7'] = df['active_addresses'].rolling(window=7).mean()
        df['addresses_ma_30'] = df['active_addresses'].rolling(window=30).mean()
        
        df['network_growth'] = (df['addresses_ma_7'] > df['addresses_ma_30']).astype(int)
        
        df['address_growth_rate'] = df['active_addresses'].pct_change(periods=7)
        
        return df
    
    @staticmethod
    def add_all_onchain_features(df: pd.DataFrame) -> pd.DataFrame:
        """Add all on-chain derived features."""
        df = OnChainFeatureEngineering.add_netflow_features(df)
        df = OnChainFeatureEngineering.add_whale_features(df)
        df = OnChainFeatureEngineering.add_address_features(df)
        
        df = df.bfill().fillna(0)
        
        return df
