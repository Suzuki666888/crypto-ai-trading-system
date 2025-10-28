from prometheus_client import Counter, Gauge, Histogram, Summary, start_http_server
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import requests
import json

class PrometheusMetrics:
    """
    Export trading metrics to Prometheus for monitoring.
    """
    
    def __init__(self, port: int = 8000):
        self.port = port
        
        self.trades_total = Counter('trades_total', 'Total number of trades', ['strategy', 'symbol', 'side'])
        
        self.pnl_total = Gauge('pnl_total', 'Total profit/loss', ['strategy'])
        
        self.portfolio_value = Gauge('portfolio_value', 'Current portfolio value')
        
        self.open_positions = Gauge('open_positions', 'Number of open positions', ['strategy'])
        
        self.trade_duration = Histogram('trade_duration_seconds', 'Trade duration in seconds')
        
        self.order_latency = Summary('order_latency_seconds', 'Order execution latency')
        
        self.drawdown = Gauge('current_drawdown', 'Current drawdown percentage')
        
        self.win_rate = Gauge('win_rate', 'Win rate percentage', ['strategy'])
        
        self.sharpe_ratio = Gauge('sharpe_ratio', 'Sharpe ratio', ['strategy'])
        
        self.api_errors = Counter('api_errors_total', 'Total API errors', ['exchange', 'endpoint'])
        
        self.strategy_signals = Counter('strategy_signals_total', 'Strategy signals generated', 
                                       ['strategy', 'signal_type'])
        
        self.server_started = False
    
    def start_server(self):
        """
        Start Prometheus HTTP server.
        """
        if not self.server_started:
            start_http_server(self.port)
            self.server_started = True
    
    def record_trade(self, strategy: str, symbol: str, side: str):
        """
        Record a new trade.
        """
        self.trades_total.labels(strategy=strategy, symbol=symbol, side=side).inc()
    
    def update_pnl(self, strategy: str, pnl: float):
        """
        Update P&L metric.
        """
        self.pnl_total.labels(strategy=strategy).set(pnl)
    
    def update_portfolio_value(self, value: float):
        """
        Update portfolio value.
        """
        self.portfolio_value.set(value)
    
    def update_positions_count(self, strategy: str, count: int):
        """
        Update open positions count.
        """
        self.open_positions.labels(strategy=strategy).set(count)
    
    def record_trade_duration(self, duration_seconds: float):
        """
        Record trade duration.
        """
        self.trade_duration.observe(duration_seconds)
    
    def record_order_latency(self, latency_seconds: float):
        """
        Record order execution latency.
        """
        self.order_latency.observe(latency_seconds)
    
    def update_drawdown(self, drawdown_pct: float):
        """
        Update current drawdown.
        """
        self.drawdown.set(drawdown_pct)
    
    def update_win_rate(self, strategy: str, win_rate_pct: float):
        """
        Update win rate.
        """
        self.win_rate.labels(strategy=strategy).set(win_rate_pct)
    
    def update_sharpe_ratio(self, strategy: str, sharpe: float):
        """
        Update Sharpe ratio.
        """
        self.sharpe_ratio.labels(strategy=strategy).set(sharpe)
    
    def record_api_error(self, exchange: str, endpoint: str):
        """
        Record API error.
        """
        self.api_errors.labels(exchange=exchange, endpoint=endpoint).inc()
    
    def record_signal(self, strategy: str, signal_type: str):
        """
        Record strategy signal.
        """
        self.strategy_signals.labels(strategy=strategy, signal_type=signal_type).inc()


class AnomalyDetector:
    """
    Detect anomalies in trading performance and market conditions.
    """
    
    def __init__(self, z_score_threshold: float = 3.0):
        self.z_score_threshold = z_score_threshold
        self.history = {}
    
    def detect_price_anomaly(self, df: pd.DataFrame, window: int = 20) -> pd.Series:
        """
        Detect price anomalies using z-score.
        """
        returns = df['close'].pct_change()
        
        rolling_mean = returns.rolling(window=window).mean()
        rolling_std = returns.rolling(window=window).std()
        
        z_scores = (returns - rolling_mean) / rolling_std
        
        anomalies = abs(z_scores) > self.z_score_threshold
        
        return anomalies
    
    def detect_volume_anomaly(self, df: pd.DataFrame, window: int = 20) -> pd.Series:
        """
        Detect volume anomalies.
        """
        volume_mean = df['volume'].rolling(window=window).mean()
        volume_std = df['volume'].rolling(window=window).std()
        
        z_scores = (df['volume'] - volume_mean) / volume_std
        
        anomalies = z_scores > self.z_score_threshold
        
        return anomalies
    
    def detect_performance_degradation(self, returns: pd.Series, 
                                      baseline_sharpe: float,
                                      window: int = 50) -> bool:
        """
        Detect if strategy performance has degraded.
        """
        if len(returns) < window:
            return False
        
        recent_returns = returns.tail(window)
        
        recent_sharpe = recent_returns.mean() / recent_returns.std() if recent_returns.std() > 0 else 0
        
        degradation = recent_sharpe < (baseline_sharpe * 0.5)
        
        return degradation
    
    def detect_drawdown_anomaly(self, portfolio_values: pd.Series,
                               max_acceptable_drawdown: float = 0.2) -> bool:
        """
        Detect if drawdown exceeds acceptable threshold.
        """
        cummax = portfolio_values.cummax()
        drawdown = (portfolio_values - cummax) / cummax
        current_drawdown = abs(drawdown.iloc[-1])
        
        return current_drawdown > max_acceptable_drawdown
    
    def detect_correlation_breakdown(self, returns1: pd.Series, returns2: pd.Series,
                                    expected_correlation: float,
                                    window: int = 30) -> bool:
        """
        Detect if correlation between assets/strategies breaks down.
        """
        if len(returns1) < window or len(returns2) < window:
            return False
        
        recent_corr = returns1.tail(window).corr(returns2.tail(window))
        
        correlation_change = abs(recent_corr - expected_correlation)
        
        return correlation_change > 0.5


class TelegramAlertsBot:
    """
    Telegram bot for sending trading alerts and notifications.
    """
    
    def __init__(self, bot_token: Optional[str] = None, chat_id: Optional[str] = None):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}" if bot_token else None
        self.alert_history = []
    
    def send_message(self, message: str) -> bool:
        """
        Send a text message via Telegram.
        """
        if not self.base_url or not self.chat_id:
            print(f"[Telegram Alert]: {message}")
            self.alert_history.append({
                'timestamp': datetime.now(),
                'message': message,
                'type': 'info'
            })
            return True
        
        try:
            url = f"{self.base_url}/sendMessage"
            data = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, json=data, timeout=10)
            
            self.alert_history.append({
                'timestamp': datetime.now(),
                'message': message,
                'type': 'info',
                'sent': response.status_code == 200
            })
            
            return response.status_code == 200
            
        except Exception as e:
            print(f"Error sending Telegram message: {str(e)}")
            return False
    
    def send_trade_alert(self, strategy: str, symbol: str, side: str, 
                        amount: float, price: float):
        """
        Send alert for new trade.
        """
        message = f"""
🔔 <b>New Trade</b>
Strategy: {strategy}
Symbol: {symbol}
Side: {side.upper()}
Amount: {amount}
Price: ${price:.2f}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """
        
        self.send_message(message.strip())
    
    def send_pnl_alert(self, strategy: str, pnl: float, pnl_pct: float):
        """
        Send P&L update alert.
        """
        emoji = "🟢" if pnl > 0 else "🔴"
        
        message = f"""
{emoji} <b>P&L Update</b>
Strategy: {strategy}
P&L: ${pnl:.2f} ({pnl_pct:+.2f}%)
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """
        
        self.send_message(message.strip())
    
    def send_risk_alert(self, alert_type: str, details: str):
        """
        Send risk management alert.
        """
        message = f"""
⚠️ <b>Risk Alert</b>
Type: {alert_type}
Details: {details}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """
        
        self.send_message(message.strip())
    
    def send_anomaly_alert(self, anomaly_type: str, symbol: str, details: str):
        """
        Send anomaly detection alert.
        """
        message = f"""
🚨 <b>Anomaly Detected</b>
Type: {anomaly_type}
Symbol: {symbol}
Details: {details}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """
        
        self.send_message(message.strip())
    
    def send_performance_report(self, strategy: str, metrics: Dict):
        """
        Send daily/weekly performance report.
        """
        message = f"""
📊 <b>Performance Report</b>
Strategy: {strategy}
Total Return: {metrics.get('total_return', 0):.2f}%
Sharpe Ratio: {metrics.get('sharpe_ratio', 0):.2f}
Win Rate: {metrics.get('win_rate', 0):.2f}%
Max Drawdown: {metrics.get('max_drawdown', 0):.2f}%
Total Trades: {metrics.get('total_trades', 0)}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """
        
        self.send_message(message.strip())
    
    def get_alert_history(self, limit: int = 50) -> List[Dict]:
        """
        Get recent alert history.
        """
        return self.alert_history[-limit:]


class PerformanceMonitor:
    """
    Comprehensive performance monitoring system.
    """
    
    def __init__(self, metrics: PrometheusMetrics, 
                 telegram: TelegramAlertsBot,
                 anomaly_detector: AnomalyDetector):
        self.metrics = metrics
        self.telegram = telegram
        self.anomaly_detector = anomaly_detector
        self.monitoring_active = False
    
    def monitor_portfolio(self, portfolio_value: float, positions: Dict,
                         strategies_pnl: Dict[str, float]):
        """
        Monitor overall portfolio health.
        """
        self.metrics.update_portfolio_value(portfolio_value)
        
        for strategy, pnl in strategies_pnl.items():
            self.metrics.update_pnl(strategy, pnl)
    
    def monitor_strategy(self, strategy_name: str, performance_metrics: Dict):
        """
        Monitor individual strategy performance.
        """
        self.metrics.update_win_rate(strategy_name, performance_metrics.get('win_rate', 0))
        self.metrics.update_sharpe_ratio(strategy_name, performance_metrics.get('sharpe_ratio', 0))
        self.metrics.update_drawdown(performance_metrics.get('max_drawdown', 0))
        
        if performance_metrics.get('win_rate', 0) < 40:
            self.telegram.send_risk_alert(
                'Low Win Rate',
                f"{strategy_name} win rate dropped to {performance_metrics['win_rate']:.1f}%"
            )
    
    def monitor_market_conditions(self, df: pd.DataFrame, symbol: str):
        """
        Monitor market for anomalies.
        """
        price_anomalies = self.anomaly_detector.detect_price_anomaly(df)
        volume_anomalies = self.anomaly_detector.detect_volume_anomaly(df)
        
        if price_anomalies.iloc[-1]:
            self.telegram.send_anomaly_alert(
                'Price Spike',
                symbol,
                f"Unusual price movement detected: {df['close'].pct_change().iloc[-1]*100:.2f}%"
            )
        
        if volume_anomalies.iloc[-1]:
            self.telegram.send_anomaly_alert(
                'Volume Surge',
                symbol,
                f"Unusual volume detected: {df['volume'].iloc[-1]:,.0f}"
            )
    
    def check_risk_limits(self, portfolio_value: float, initial_capital: float,
                         max_drawdown_limit: float = 0.2):
        """
        Check if risk limits are breached.
        """
        current_drawdown = (initial_capital - portfolio_value) / initial_capital
        
        if current_drawdown > max_drawdown_limit:
            self.telegram.send_risk_alert(
                'Max Drawdown Breached',
                f"Current drawdown: {current_drawdown*100:.2f}%, Limit: {max_drawdown_limit*100:.2f}%"
            )
            return False
        
        return True
    
    def generate_daily_report(self, strategies_performance: Dict[str, Dict]):
        """
        Generate and send daily performance report.
        """
        for strategy, metrics in strategies_performance.items():
            self.telegram.send_performance_report(strategy, metrics)
