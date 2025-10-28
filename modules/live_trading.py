import ccxt
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import time
import threading
import websocket
import json
from collections import deque

class OrderManagementSystem:
    """
    Order Management System for live trading with smart order routing.
    """
    
    def __init__(self, exchange_name: str, api_key: Optional[str] = None, 
                 secret: Optional[str] = None, testnet: bool = True):
        self.exchange_name = exchange_name
        self.testnet = testnet
        
        if exchange_name == 'binance':
            if testnet:
                self.exchange = ccxt.binance({
                    'apiKey': api_key,
                    'secret': secret,
                    'options': {'defaultType': 'future'},
                    'urls': {'api': 'https://testnet.binancefuture.com'}
                })
            else:
                self.exchange = ccxt.binance({
                    'apiKey': api_key,
                    'secret': secret
                })
        elif exchange_name == 'okx':
            self.exchange = ccxt.okx({
                'apiKey': api_key,
                'secret': secret,
                'enableRateLimit': True
            })
        else:
            self.exchange = ccxt.bybit({
                'apiKey': api_key,
                'secret': secret,
                'enableRateLimit': True
            })
        
        self.active_orders = {}
        self.order_history = []
        self.positions = {}
        
    def create_market_order(self, symbol: str, side: str, amount: float) -> Dict:
        """
        Create a market order.
        """
        try:
            order = self.exchange.create_market_order(symbol, side, amount)
            
            order_record = {
                'id': order['id'],
                'symbol': symbol,
                'side': side,
                'type': 'market',
                'amount': amount,
                'timestamp': datetime.now(),
                'status': order['status'],
                'filled': order.get('filled', 0),
                'price': order.get('price', 0)
            }
            
            self.order_history.append(order_record)
            
            return order_record
            
        except Exception as e:
            return {
                'error': str(e),
                'symbol': symbol,
                'side': side,
                'amount': amount,
                'status': 'failed'
            }
    
    def create_limit_order(self, symbol: str, side: str, amount: float, price: float) -> Dict:
        """
        Create a limit order.
        """
        try:
            order = self.exchange.create_limit_order(symbol, side, amount, price)
            
            order_record = {
                'id': order['id'],
                'symbol': symbol,
                'side': side,
                'type': 'limit',
                'amount': amount,
                'price': price,
                'timestamp': datetime.now(),
                'status': order['status']
            }
            
            self.active_orders[order['id']] = order_record
            self.order_history.append(order_record)
            
            return order_record
            
        except Exception as e:
            return {
                'error': str(e),
                'symbol': symbol,
                'side': side,
                'amount': amount,
                'status': 'failed'
            }
    
    def cancel_order(self, order_id: str, symbol: str) -> bool:
        """
        Cancel an active order.
        """
        try:
            self.exchange.cancel_order(order_id, symbol)
            
            if order_id in self.active_orders:
                self.active_orders[order_id]['status'] = 'cancelled'
                del self.active_orders[order_id]
            
            return True
            
        except Exception as e:
            print(f"Error cancelling order: {str(e)}")
            return False
    
    def get_order_status(self, order_id: str, symbol: str) -> Dict:
        """
        Get current status of an order.
        """
        try:
            order = self.exchange.fetch_order(order_id, symbol)
            return order
        except Exception as e:
            return {'error': str(e)}
    
    def get_position(self, symbol: str) -> Dict:
        """
        Get current position for a symbol.
        """
        try:
            positions = self.exchange.fetch_positions([symbol])
            if positions:
                return positions[0]
            return {}
        except Exception as e:
            return {'error': str(e)}
    
    def close_position(self, symbol: str) -> Dict:
        """
        Close an open position.
        """
        position = self.get_position(symbol)
        
        if 'contracts' in position and position['contracts'] > 0:
            side = 'sell' if position['side'] == 'long' else 'buy'
            amount = abs(position['contracts'])
            
            return self.create_market_order(symbol, side, amount)
        
        return {'status': 'no_position'}


class SmartOrderRouter:
    """
    Smart order routing with TWAP and VWAP algorithms.
    """
    
    def __init__(self, oms: OrderManagementSystem):
        self.oms = oms
        
    def execute_twap(self, symbol: str, side: str, total_amount: float,
                     duration_minutes: int = 60, num_slices: int = 10) -> List[Dict]:
        """
        Execute Time-Weighted Average Price (TWAP) order.
        Splits order into equal slices over time.
        """
        slice_amount = total_amount / num_slices
        interval_seconds = (duration_minutes * 60) / num_slices
        
        orders = []
        
        for i in range(num_slices):
            order = self.oms.create_market_order(symbol, side, slice_amount)
            orders.append(order)
            
            if i < num_slices - 1:
                time.sleep(interval_seconds)
        
        return orders
    
    def execute_vwap(self, symbol: str, side: str, total_amount: float,
                     historical_data: pd.DataFrame, num_slices: int = 10) -> List[Dict]:
        """
        Execute Volume-Weighted Average Price (VWAP) order.
        Splits order proportional to historical volume pattern.
        """
        recent_volumes = historical_data['volume'].tail(num_slices).values
        
        volume_weights = recent_volumes / recent_volumes.sum()
        
        orders = []
        
        for weight in volume_weights:
            slice_amount = total_amount * weight
            
            if slice_amount > 0:
                order = self.oms.create_market_order(symbol, side, slice_amount)
                orders.append(order)
                
                time.sleep(30)
        
        return orders
    
    def execute_iceberg(self, symbol: str, side: str, total_amount: float,
                       visible_amount: float) -> List[Dict]:
        """
        Execute iceberg order - shows only small visible portion.
        """
        orders = []
        remaining = total_amount
        
        while remaining > 0:
            slice_amount = min(visible_amount, remaining)
            
            order = self.oms.create_limit_order(
                symbol, side, slice_amount,
                self._get_current_price(symbol, side)
            )
            
            orders.append(order)
            remaining -= slice_amount
            
            time.sleep(10)
        
        return orders
    
    def _get_current_price(self, symbol: str, side: str) -> float:
        """
        Get current best bid/ask price.
        """
        try:
            ticker = self.oms.exchange.fetch_ticker(symbol)
            return ticker['ask'] if side == 'buy' else ticker['bid']
        except:
            return 0


class LiveTradingEngine:
    """
    Main engine for live trading execution with real-time data.
    """
    
    def __init__(self, oms: OrderManagementSystem, router: SmartOrderRouter):
        self.oms = oms
        self.router = router
        self.active = False
        self.strategy = None
        self.current_position = None
        self.real_time_data = deque(maxlen=1000)
        self.ws_thread = None
        
    def set_strategy(self, strategy):
        """
        Set the trading strategy to use.
        """
        self.strategy = strategy
    
    def start(self, symbol: str, timeframe: str = '1m'):
        """
        Start live trading execution.
        """
        self.active = True
        
        self.ws_thread = threading.Thread(
            target=self._run_trading_loop,
            args=(symbol, timeframe)
        )
        self.ws_thread.start()
    
    def stop(self):
        """
        Stop live trading execution.
        """
        self.active = False
        if self.ws_thread:
            self.ws_thread.join()
    
    def _run_trading_loop(self, symbol: str, timeframe: str):
        """
        Main trading loop - monitors data and executes trades.
        """
        while self.active:
            try:
                current_data = self._fetch_latest_data(symbol, timeframe)
                
                if current_data is not None and self.strategy:
                    signal = self.strategy.generate_signals(current_data)
                    
                    self._execute_signal(symbol, signal.iloc[-1] if len(signal) > 0 else 0)
                
                time.sleep(60)
                
            except Exception as e:
                print(f"Error in trading loop: {str(e)}")
                time.sleep(60)
    
    def _fetch_latest_data(self, symbol: str, timeframe: str) -> Optional[pd.DataFrame]:
        """
        Fetch latest market data.
        """
        try:
            ohlcv = self.oms.exchange.fetch_ohlcv(symbol, timeframe, limit=100)
            
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            
            return df
            
        except Exception as e:
            print(f"Error fetching data: {str(e)}")
            return None
    
    def _execute_signal(self, symbol: str, signal: int):
        """
        Execute trading signal.
        """
        current_position = self.oms.get_position(symbol)
        
        if signal == 1 and (not current_position or current_position.get('side') != 'long'):
            if current_position and current_position.get('side') == 'short':
                self.oms.close_position(symbol)
            
            self.oms.create_market_order(symbol, 'buy', 0.001)
        
        elif signal == -1 and (not current_position or current_position.get('side') != 'short'):
            if current_position and current_position.get('side') == 'long':
                self.oms.close_position(symbol)
            
            self.oms.create_market_order(symbol, 'sell', 0.001)
        
        elif signal == 0 and current_position:
            self.oms.close_position(symbol)
