import pandas as pd
import numpy as np
import vectorbt as vbt
from typing import Dict, Optional, Tuple
from datetime import datetime

class BacktestEngine:
    def __init__(self, initial_capital: float = 10000, commission: float = 0.001, slippage: float = 0.0005):
        self.initial_capital = initial_capital
        self.commission = commission
        self.slippage = slippage
    
    def run_backtest(self, df: pd.DataFrame, signals: pd.Series, 
                     direction: str = 'both') -> vbt.Portfolio:
        close_prices = df['close']
        
        if direction == 'longonly':
            long_entries = (signals == 1) & (signals.shift(1) != 1)
            long_exits = (signals.shift(1) == 1) & (signals != 1)
            
            portfolio = vbt.Portfolio.from_signals(
                close_prices,
                entries=long_entries,
                exits=long_exits,
                init_cash=self.initial_capital,
                fees=self.commission,
                slippage=self.slippage,
                freq='1H'
            )
        
        elif direction == 'shortonly':
            short_entries = (signals == -1) & (signals.shift(1) != -1)
            short_exits = (signals.shift(1) == -1) & (signals != -1)
            
            portfolio = vbt.Portfolio.from_signals(
                close_prices,
                entries=short_entries,
                exits=short_exits,
                short_entries=short_entries,
                init_cash=self.initial_capital,
                fees=self.commission,
                slippage=self.slippage,
                freq='1H'
            )
        
        else:
            long_entries = (signals == 1) & (signals.shift(1) != 1)
            short_entries = (signals == -1) & (signals.shift(1) != -1)
            
            long_exits = (signals.shift(1) == 1) & (signals != 1)
            short_exits = (signals.shift(1) == -1) & (signals != -1)
            
            portfolio = vbt.Portfolio.from_signals(
                close_prices,
                entries=long_entries,
                exits=long_exits,
                short_entries=short_entries,
                short_exits=short_exits,
                init_cash=self.initial_capital,
                fees=self.commission,
                slippage=self.slippage,
                freq='1H'
            )
        
        return portfolio
    
    def calculate_metrics(self, portfolio: vbt.Portfolio) -> Dict:
        total_return = portfolio.total_return() * 100
        sharpe_ratio = portfolio.sharpe_ratio()
        max_drawdown = portfolio.max_drawdown() * 100
        win_rate = portfolio.trades.win_rate() * 100 if portfolio.trades.count() > 0 else 0
        total_trades = portfolio.trades.count()
        
        profit_factor = 0
        if portfolio.trades.count() > 0:
            winning_trades = portfolio.trades.winning.pnl.sum()
            losing_trades = abs(portfolio.trades.losing.pnl.sum())
            if losing_trades > 0:
                profit_factor = winning_trades / losing_trades
        
        metrics = {
            'Total Return (%)': total_return,
            'Sharpe Ratio': sharpe_ratio,
            'Max Drawdown (%)': max_drawdown,
            'Win Rate (%)': win_rate,
            'Total Trades': total_trades,
            'Profit Factor': profit_factor,
            'Final Portfolio Value': portfolio.final_value(),
            'Total PnL': portfolio.total_profit()
        }
        
        return metrics
    
    def walk_forward_analysis(self, df: pd.DataFrame, strategy, 
                             train_periods: int = 100, test_periods: int = 20) -> Dict:
        results = []
        total_length = len(df)
        
        for i in range(0, total_length - train_periods - test_periods, test_periods):
            train_data = df.iloc[i:i+train_periods]
            test_data = df.iloc[i+train_periods:i+train_periods+test_periods]
            
            signals_test = strategy.generate_positions(test_data)
            
            portfolio = self.run_backtest(test_data, signals_test)
            metrics = self.calculate_metrics(portfolio)
            
            results.append({
                'period': i,
                'start_date': test_data.index[0],
                'end_date': test_data.index[-1],
                **metrics
            })
        
        return pd.DataFrame(results)
    
    def monte_carlo_simulation(self, returns: pd.Series, n_simulations: int = 1000, 
                               n_periods: int = 252) -> pd.DataFrame:
        simulations = np.zeros((n_periods, n_simulations))
        
        for i in range(n_simulations):
            random_returns = np.random.choice(returns.dropna(), size=n_periods, replace=True)
            cumulative_returns = (1 + random_returns).cumprod()
            simulations[:, i] = cumulative_returns
        
        return pd.DataFrame(simulations)
