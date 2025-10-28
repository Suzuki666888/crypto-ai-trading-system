import pandas as pd
import numpy as np
from typing import Optional

class RiskManager:
    def __init__(self, 
                 max_position_size: float = 0.1,
                 max_drawdown: float = 0.2,
                 stop_loss_pct: float = 0.05,
                 take_profit_pct: float = 0.10,
                 max_leverage: float = 1.0):
        self.max_position_size = max_position_size
        self.max_drawdown = max_drawdown
        self.stop_loss_pct = stop_loss_pct
        self.take_profit_pct = take_profit_pct
        self.max_leverage = max_leverage
    
    def calculate_position_size(self, portfolio_value: float, risk_per_trade: float = 0.02) -> float:
        position_size = portfolio_value * risk_per_trade
        max_allowed = portfolio_value * self.max_position_size
        return min(position_size, max_allowed)
    
    def apply_stop_loss(self, entry_price: float, position_type: str = 'long') -> float:
        if position_type == 'long':
            return entry_price * (1 - self.stop_loss_pct)
        else:
            return entry_price * (1 + self.stop_loss_pct)
    
    def apply_take_profit(self, entry_price: float, position_type: str = 'long') -> float:
        if position_type == 'long':
            return entry_price * (1 + self.take_profit_pct)
        else:
            return entry_price * (1 - self.take_profit_pct)
    
    def check_drawdown(self, portfolio_values: pd.Series) -> bool:
        peak = portfolio_values.cummax()
        drawdown = (portfolio_values - peak) / peak
        current_drawdown = abs(drawdown.iloc[-1])
        
        return current_drawdown > self.max_drawdown
    
    def calculate_kelly_criterion(self, win_rate: float, avg_win: float, avg_loss: float) -> float:
        if avg_loss == 0:
            return 0
        
        b = avg_win / avg_loss
        p = win_rate
        q = 1 - p
        
        kelly = (b * p - q) / b
        
        return max(0, min(kelly * 0.5, self.max_position_size))
    
    def calculate_var(self, returns: pd.Series, confidence_level: float = 0.95) -> float:
        return np.percentile(returns, (1 - confidence_level) * 100)
    
    def apply_risk_limits(self, positions: pd.Series, portfolio_value: float) -> pd.Series:
        adjusted_positions = positions.copy()
        
        max_position = portfolio_value * self.max_position_size
        adjusted_positions = adjusted_positions.clip(-max_position, max_position)
        
        return adjusted_positions
