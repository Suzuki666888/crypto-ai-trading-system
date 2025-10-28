import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from scipy.optimize import minimize
import vectorbt as vbt

class MultiStrategyPortfolio:
    """
    Manages multiple trading strategies with risk aggregation and portfolio optimization.
    """
    
    def __init__(self, initial_capital: float = 10000):
        self.initial_capital = initial_capital
        self.strategies = {}
        self.strategy_weights = {}
        self.correlation_matrix = None
        self.performance_history = []
        
    def add_strategy(self, name: str, strategy, weight: float = 1.0):
        """
        Add a strategy to the portfolio.
        """
        self.strategies[name] = strategy
        self.strategy_weights[name] = weight
        self._normalize_weights()
    
    def remove_strategy(self, name: str):
        """
        Remove a strategy from the portfolio.
        """
        if name in self.strategies:
            del self.strategies[name]
            del self.strategy_weights[name]
            self._normalize_weights()
    
    def _normalize_weights(self):
        """
        Normalize strategy weights to sum to 1.
        """
        total_weight = sum(self.strategy_weights.values())
        if total_weight > 0:
            for name in self.strategy_weights:
                self.strategy_weights[name] /= total_weight
    
    def generate_combined_signals(self, df: pd.DataFrame, method: str = 'weighted') -> pd.Series:
        """
        Combine signals from multiple strategies.
        
        Methods:
        - 'weighted': Weighted average of signals
        - 'majority': Majority vote
        - 'all_agree': Only trade when all strategies agree
        """
        all_signals = {}
        
        for name, strategy in self.strategies.items():
            signals = strategy.generate_positions(df)
            all_signals[name] = signals
        
        signals_df = pd.DataFrame(all_signals)
        
        if method == 'weighted':
            weights = [self.strategy_weights[name] for name in signals_df.columns]
            combined = signals_df.multiply(weights, axis=1).sum(axis=1)
            
            combined_signals = pd.Series(0, index=df.index)
            combined_signals[combined > 0.5] = 1
            combined_signals[combined < -0.5] = -1
        
        elif method == 'majority':
            combined_signals = signals_df.mode(axis=1)[0]
        
        elif method == 'all_agree':
            combined_signals = pd.Series(0, index=df.index)
            
            all_long = (signals_df == 1).all(axis=1)
            all_short = (signals_df == -1).all(axis=1)
            
            combined_signals[all_long] = 1
            combined_signals[all_short] = -1
        
        else:
            raise ValueError(f"Unknown combination method: {method}")
        
        return combined_signals
    
    def calculate_correlation_matrix(self, returns_data: Dict[str, pd.Series]) -> pd.DataFrame:
        """
        Calculate correlation matrix between strategy returns.
        """
        returns_df = pd.DataFrame(returns_data)
        self.correlation_matrix = returns_df.corr()
        return self.correlation_matrix
    
    def optimize_weights(self, returns_data: Dict[str, pd.Series], 
                        method: str = 'sharpe') -> Dict[str, float]:
        """
        Optimize strategy weights using portfolio optimization.
        
        Methods:
        - 'sharpe': Maximize Sharpe ratio
        - 'min_variance': Minimize portfolio variance
        - 'equal_risk': Equal risk contribution
        """
        returns_df = pd.DataFrame(returns_data)
        mean_returns = returns_df.mean()
        cov_matrix = returns_df.cov()
        
        n_strategies = len(returns_data)
        
        initial_weights = np.array([1/n_strategies] * n_strategies)
        
        bounds = tuple((0, 1) for _ in range(n_strategies))
        
        constraints = {'type': 'eq', 'fun': lambda w: np.sum(w) - 1}
        
        if method == 'sharpe':
            def objective(weights):
                portfolio_return = np.sum(mean_returns * weights)
                portfolio_std = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
                sharpe = -portfolio_return / portfolio_std if portfolio_std > 0 else 0
                return sharpe
        
        elif method == 'min_variance':
            def objective(weights):
                return np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
        
        elif method == 'equal_risk':
            def objective(weights):
                portfolio_var = np.dot(weights.T, np.dot(cov_matrix, weights))
                marginal_contrib = np.dot(cov_matrix, weights)
                risk_contrib = weights * marginal_contrib / np.sqrt(portfolio_var)
                return np.sum((risk_contrib - risk_contrib.mean())**2)
        
        else:
            raise ValueError(f"Unknown optimization method: {method}")
        
        result = minimize(
            objective,
            initial_weights,
            method='SLSQP',
            bounds=bounds,
            constraints=constraints
        )
        
        if result.success:
            optimized_weights = dict(zip(returns_data.keys(), result.x))
            self.strategy_weights = optimized_weights
            return optimized_weights
        else:
            return self.strategy_weights
    
    def calculate_portfolio_metrics(self, returns_data: Dict[str, pd.Series]) -> Dict:
        """
        Calculate portfolio-level metrics.
        """
        returns_df = pd.DataFrame(returns_data)
        
        weights = np.array([self.strategy_weights.get(name, 0) for name in returns_df.columns])
        
        portfolio_returns = (returns_df * weights).sum(axis=1)
        
        total_return = (1 + portfolio_returns).prod() - 1
        
        annualized_return = (1 + total_return) ** (252 / len(portfolio_returns)) - 1
        
        volatility = portfolio_returns.std() * np.sqrt(252)
        
        sharpe_ratio = annualized_return / volatility if volatility > 0 else 0
        
        cumulative_returns = (1 + portfolio_returns).cumprod()
        running_max = cumulative_returns.cummax()
        drawdown = (cumulative_returns - running_max) / running_max
        max_drawdown = drawdown.min()
        
        metrics = {
            'total_return': total_return * 100,
            'annualized_return': annualized_return * 100,
            'volatility': volatility * 100,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown * 100,
            'portfolio_returns': portfolio_returns
        }
        
        return metrics
    
    def get_risk_contribution(self, returns_data: Dict[str, pd.Series]) -> pd.DataFrame:
        """
        Calculate risk contribution of each strategy to the portfolio.
        """
        returns_df = pd.DataFrame(returns_data)
        cov_matrix = returns_df.cov()
        
        weights = np.array([self.strategy_weights.get(name, 0) for name in returns_df.columns])
        
        portfolio_var = np.dot(weights.T, np.dot(cov_matrix, weights))
        portfolio_std = np.sqrt(portfolio_var)
        
        marginal_contrib = np.dot(cov_matrix, weights)
        
        risk_contrib = weights * marginal_contrib / portfolio_std if portfolio_std > 0 else weights * 0
        
        risk_contrib_pct = risk_contrib / risk_contrib.sum() * 100 if risk_contrib.sum() > 0 else risk_contrib * 0
        
        risk_df = pd.DataFrame({
            'strategy': returns_df.columns,
            'weight': weights,
            'risk_contribution': risk_contrib,
            'risk_contribution_pct': risk_contrib_pct
        })
        
        return risk_df
    
    def rebalance_portfolio(self, current_positions: Dict[str, float],
                           target_weights: Optional[Dict[str, float]] = None) -> Dict[str, float]:
        """
        Calculate rebalancing trades to reach target weights.
        """
        if target_weights is None:
            target_weights = self.strategy_weights
        
        total_value = sum(current_positions.values())
        
        rebalance_trades = {}
        
        for strategy, target_weight in target_weights.items():
            target_value = total_value * target_weight
            current_value = current_positions.get(strategy, 0)
            trade_value = target_value - current_value
            rebalance_trades[strategy] = trade_value
        
        return rebalance_trades
    
    def backtest_portfolio(self, df: pd.DataFrame, 
                          combination_method: str = 'weighted') -> Dict:
        """
        Backtest the multi-strategy portfolio.
        """
        combined_signals = self.generate_combined_signals(df, combination_method)
        
        close_prices = df['close']
        
        long_entries = (combined_signals == 1) & (combined_signals.shift(1) != 1)
        long_exits = (combined_signals.shift(1) == 1) & (combined_signals != 1)
        
        portfolio = vbt.Portfolio.from_signals(
            close_prices,
            entries=long_entries,
            exits=long_exits,
            init_cash=self.initial_capital,
            fees=0.001,
            slippage=0.0005,
            freq='1H'
        )
        
        metrics = {
            'total_return': portfolio.total_return() * 100,
            'sharpe_ratio': portfolio.sharpe_ratio(),
            'max_drawdown': portfolio.max_drawdown() * 100,
            'total_trades': portfolio.trades.count(),
            'final_value': portfolio.final_value(),
            'portfolio': portfolio
        }
        
        return metrics


class PortfolioRiskAggregator:
    """
    Aggregate and monitor risk across multiple strategies.
    """
    
    def __init__(self, max_portfolio_var: float = 0.04):
        self.max_portfolio_var = max_portfolio_var
        self.risk_limits = {}
    
    def set_strategy_risk_limit(self, strategy_name: str, max_var: float):
        """
        Set VAR limit for a specific strategy.
        """
        self.risk_limits[strategy_name] = max_var
    
    def calculate_aggregate_var(self, strategy_returns: Dict[str, pd.Series],
                               weights: Dict[str, float],
                               confidence_level: float = 0.95) -> float:
        """
        Calculate portfolio-level Value at Risk.
        """
        returns_df = pd.DataFrame(strategy_returns)
        
        weight_array = np.array([weights.get(name, 0) for name in returns_df.columns])
        
        portfolio_returns = (returns_df * weight_array).sum(axis=1)
        
        var = np.percentile(portfolio_returns, (1 - confidence_level) * 100)
        
        return abs(var)
    
    def check_risk_limits(self, strategy_returns: Dict[str, pd.Series],
                         weights: Dict[str, float]) -> Dict:
        """
        Check if portfolio risk is within limits.
        """
        portfolio_var = self.calculate_aggregate_var(strategy_returns, weights)
        
        status = {
            'portfolio_var': portfolio_var,
            'max_portfolio_var': self.max_portfolio_var,
            'within_limits': portfolio_var <= self.max_portfolio_var,
            'strategy_checks': {}
        }
        
        for strategy, returns in strategy_returns.items():
            if strategy in self.risk_limits:
                strategy_var = abs(np.percentile(returns, 5))
                within_limit = strategy_var <= self.risk_limits[strategy]
                status['strategy_checks'][strategy] = {
                    'var': strategy_var,
                    'limit': self.risk_limits[strategy],
                    'within_limit': within_limit
                }
        
        return status
    
    def suggest_rebalancing(self, strategy_returns: Dict[str, pd.Series],
                           current_weights: Dict[str, float]) -> Dict[str, float]:
        """
        Suggest weight adjustments to reduce portfolio risk.
        """
        portfolio_var = self.calculate_aggregate_var(strategy_returns, current_weights)
        
        if portfolio_var <= self.max_portfolio_var:
            return current_weights
        
        returns_df = pd.DataFrame(strategy_returns)
        volatilities = returns_df.std()
        
        inverse_vol = 1 / volatilities
        suggested_weights = inverse_vol / inverse_vol.sum()
        
        return dict(suggested_weights)
