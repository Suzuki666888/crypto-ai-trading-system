import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional

class PaperTradingEngine:
    def __init__(self, initial_capital: float = 10000, commission: float = 0.001):
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.commission = commission
        self.positions = {}
        self.trade_history = []
        self.portfolio_history = []
        self.current_prices = {}
        
    def execute_trade(self, symbol: str, action: str, quantity: float, price: float, timestamp: datetime) -> Dict:
        commission_cost = quantity * price * self.commission
        
        self.current_prices[symbol] = price
        
        trade = {
            'timestamp': timestamp,
            'symbol': symbol,
            'action': action,
            'quantity': quantity,
            'price': price,
            'commission': commission_cost,
            'status': 'executed'
        }
        
        if action == 'buy':
            total_cost = quantity * price + commission_cost
            if total_cost > self.current_capital:
                trade['status'] = 'rejected'
                trade['reason'] = 'Insufficient capital'
                return trade
            
            self.current_capital -= total_cost
            
            if symbol in self.positions:
                old_qty = self.positions[symbol]['quantity']
                old_avg_price = self.positions[symbol]['avg_price']
                new_avg_price = (old_avg_price * old_qty + price * quantity) / (old_qty + quantity)
                self.positions[symbol]['quantity'] += quantity
                self.positions[symbol]['avg_price'] = new_avg_price
            else:
                self.positions[symbol] = {
                    'quantity': quantity,
                    'avg_price': price,
                    'entry_time': timestamp
                }
        
        elif action == 'sell':
            if symbol not in self.positions or self.positions[symbol]['quantity'] < quantity:
                trade['status'] = 'rejected'
                trade['reason'] = 'Insufficient position'
                return trade
            
            total_proceeds = quantity * price - commission_cost
            self.current_capital += total_proceeds
            
            pnl = (price - self.positions[symbol]['avg_price']) * quantity - commission_cost
            trade['pnl'] = pnl
            
            self.positions[symbol]['quantity'] -= quantity
            
            if self.positions[symbol]['quantity'] == 0:
                del self.positions[symbol]
        
        self.trade_history.append(trade)
        
        self._update_portfolio_value(timestamp)
        
        return trade
    
    def _update_portfolio_value(self, timestamp: datetime):
        positions_value = sum(
            pos['quantity'] * self.current_prices.get(symbol, pos['avg_price'])
            for symbol, pos in self.positions.items()
        )
        
        total_value = self.current_capital + positions_value
        
        self.portfolio_history.append({
            'timestamp': timestamp,
            'cash': self.current_capital,
            'positions_value': positions_value,
            'total_value': total_value
        })
    
    def get_portfolio_status(self, current_market_prices: Optional[Dict[str, float]] = None) -> Dict:
        if current_market_prices:
            self.current_prices.update(current_market_prices)
        
        positions_value = sum(
            pos['quantity'] * self.current_prices.get(symbol, pos['avg_price'])
            for symbol, pos in self.positions.items()
        )
        
        total_value = self.current_capital + positions_value
        
        positions_with_pnl = {}
        for symbol, pos in self.positions.items():
            current_price = self.current_prices.get(symbol, pos['avg_price'])
            unrealized_pnl = (current_price - pos['avg_price']) * pos['quantity']
            positions_with_pnl[symbol] = {
                **pos,
                'current_price': current_price,
                'unrealized_pnl': unrealized_pnl
            }
        
        return {
            'cash': self.current_capital,
            'positions_value': positions_value,
            'total_value': total_value,
            'pnl': total_value - self.initial_capital,
            'pnl_pct': (total_value - self.initial_capital) / self.initial_capital * 100,
            'positions': positions_with_pnl
        }
    
    def get_trade_history(self) -> pd.DataFrame:
        if not self.trade_history:
            return pd.DataFrame()
        return pd.DataFrame(self.trade_history)
    
    def get_portfolio_history(self) -> pd.DataFrame:
        if not self.portfolio_history:
            return pd.DataFrame()
        return pd.DataFrame(self.portfolio_history)
    
    def reset(self):
        self.current_capital = self.initial_capital
        self.positions = {}
        self.trade_history = []
        self.portfolio_history = []
        self.current_prices = {}
