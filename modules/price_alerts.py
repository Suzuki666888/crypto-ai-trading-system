import pandas as pd
import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Callable

class PriceAlert:
    def __init__(
        self,
        alert_id: str,
        symbol: str,
        condition: str,
        target_price: float,
        message: str = "",
        active: bool = True
    ):
        self.alert_id = alert_id
        self.symbol = symbol
        self.condition = condition
        self.target_price = target_price
        self.message = message
        self.active = active
        self.created_at = datetime.now()
        self.triggered_at = None
    
    def check_condition(self, current_price: float) -> bool:
        if not self.active:
            return False
        
        if self.condition == "above":
            return current_price >= self.target_price
        elif self.condition == "below":
            return current_price <= self.target_price
        elif self.condition == "crosses_above":
            return current_price >= self.target_price
        elif self.condition == "crosses_below":
            return current_price <= self.target_price
        
        return False
    
    def trigger(self):
        self.triggered_at = datetime.now()
        self.active = False
    
    def to_dict(self) -> Dict:
        return {
            "alert_id": self.alert_id,
            "symbol": self.symbol,
            "condition": self.condition,
            "target_price": self.target_price,
            "message": self.message,
            "active": self.active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "triggered_at": self.triggered_at.isoformat() if self.triggered_at else None
        }


class AlertManager:
    def __init__(self, alerts_file: str = "alerts.json"):
        self.alerts_file = alerts_file
        self.alerts: List[PriceAlert] = []
        self.triggered_alerts: List[PriceAlert] = []
        self.load_alerts()
    
    def add_alert(
        self,
        symbol: str,
        condition: str,
        target_price: float,
        message: str = ""
    ) -> str:
        alert_id = f"alert_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.alerts)}"
        
        alert = PriceAlert(
            alert_id=alert_id,
            symbol=symbol,
            condition=condition,
            target_price=target_price,
            message=message
        )
        
        self.alerts.append(alert)
        self.save_alerts()
        
        return alert_id
    
    def remove_alert(self, alert_id: str) -> bool:
        self.alerts = [a for a in self.alerts if a.alert_id != alert_id]
        self.save_alerts()
        return True
    
    def check_alerts(self, prices: Dict[str, float]) -> List[PriceAlert]:
        triggered = []
        
        for alert in self.alerts:
            if alert.active and alert.symbol in prices:
                current_price = prices[alert.symbol]
                
                if alert.check_condition(current_price):
                    alert.trigger()
                    triggered.append(alert)
                    self.triggered_alerts.append(alert)
        
        if triggered:
            self.save_alerts()
        
        return triggered
    
    def get_active_alerts(self, symbol: str = None) -> List[PriceAlert]:
        if symbol:
            return [a for a in self.alerts if a.active and a.symbol == symbol]
        return [a for a in self.alerts if a.active]
    
    def get_triggered_alerts(self, limit: int = 10) -> List[PriceAlert]:
        return sorted(
            self.triggered_alerts,
            key=lambda x: x.triggered_at if x.triggered_at else datetime.min,
            reverse=True
        )[:limit]
    
    def clear_triggered_alerts(self):
        self.triggered_alerts = []
        self.save_alerts()
    
    def save_alerts(self):
        data = {
            "active_alerts": [a.to_dict() for a in self.alerts if a.active],
            "triggered_alerts": [a.to_dict() for a in self.triggered_alerts]
        }
        
        with open(self.alerts_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def load_alerts(self):
        if not os.path.exists(self.alerts_file):
            return
        
        try:
            with open(self.alerts_file, 'r') as f:
                data = json.load(f)
            
            for alert_data in data.get('active_alerts', []):
                alert = PriceAlert(
                    alert_id=alert_data['alert_id'],
                    symbol=alert_data['symbol'],
                    condition=alert_data['condition'],
                    target_price=alert_data['target_price'],
                    message=alert_data.get('message', ''),
                    active=alert_data.get('active', True)
                )
                if alert_data.get('created_at'):
                    alert.created_at = datetime.fromisoformat(alert_data['created_at'])
                self.alerts.append(alert)
            
            for alert_data in data.get('triggered_alerts', []):
                alert = PriceAlert(
                    alert_id=alert_data['alert_id'],
                    symbol=alert_data['symbol'],
                    condition=alert_data['condition'],
                    target_price=alert_data['target_price'],
                    message=alert_data.get('message', ''),
                    active=False
                )
                if alert_data.get('created_at'):
                    alert.created_at = datetime.fromisoformat(alert_data['created_at'])
                if alert_data.get('triggered_at'):
                    alert.triggered_at = datetime.fromisoformat(alert_data['triggered_at'])
                self.triggered_alerts.append(alert)
        
        except Exception as e:
            print(f"Error loading alerts: {e}")
    
    def get_alert_statistics(self) -> Dict:
        return {
            "total_active": len([a for a in self.alerts if a.active]),
            "total_triggered": len(self.triggered_alerts),
            "by_symbol": self._count_by_symbol(),
            "by_condition": self._count_by_condition()
        }
    
    def _count_by_symbol(self) -> Dict[str, int]:
        counts = {}
        for alert in self.alerts:
            if alert.active:
                counts[alert.symbol] = counts.get(alert.symbol, 0) + 1
        return counts
    
    def _count_by_condition(self) -> Dict[str, int]:
        counts = {}
        for alert in self.alerts:
            if alert.active:
                counts[alert.condition] = counts.get(alert.condition, 0) + 1
        return counts
