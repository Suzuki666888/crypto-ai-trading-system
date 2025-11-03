"""
API配置管理模块
管理交易所API密钥、Telegram Bot Token等敏感信息
"""
import os
import json
from typing import Dict, Optional
from dataclasses import dataclass, asdict
import ccxt

@dataclass
class ExchangeConfig:
    """交易所配置"""
    exchange_name: str
    api_key: str
    api_secret: str
    password: Optional[str] = None  # OKX需要passphrase
    testnet: bool = False
    enabled: bool = True

@dataclass
class TelegramConfig:
    """Telegram Bot配置"""
    bot_token: str
    chat_id: str
    enabled: bool = True

@dataclass
class OnChainConfig:
    """链上数据API配置"""
    provider: str  # 'coingecko', 'cryptocompare', 'glassnode'
    api_key: Optional[str] = None  # 有些API需要key
    enabled: bool = True

class APIConfigManager:
    """API配置管理器"""
    
    def __init__(self):
        self.exchanges: Dict[str, ExchangeConfig] = {}
        self.telegram: Optional[TelegramConfig] = None
        self.onchain: Optional[OnChainConfig] = None
        self._load_from_env()
    
    def _load_from_env(self):
        """从环境变量加载配置"""
        # Binance
        if os.getenv('BINANCE_API_KEY') and os.getenv('BINANCE_API_SECRET'):
            self.exchanges['binance'] = ExchangeConfig(
                exchange_name='binance',
                api_key=os.getenv('BINANCE_API_KEY'),
                api_secret=os.getenv('BINANCE_API_SECRET'),
                testnet=os.getenv('BINANCE_TESTNET', 'false').lower() == 'true'
            )
        
        # OKX
        if os.getenv('OKX_API_KEY') and os.getenv('OKX_API_SECRET'):
            self.exchanges['okx'] = ExchangeConfig(
                exchange_name='okx',
                api_key=os.getenv('OKX_API_KEY'),
                api_secret=os.getenv('OKX_API_SECRET'),
                password=os.getenv('OKX_PASSWORD'),
                testnet=os.getenv('OKX_TESTNET', 'false').lower() == 'true'
            )
        
        # Bybit
        if os.getenv('BYBIT_API_KEY') and os.getenv('BYBIT_API_SECRET'):
            self.exchanges['bybit'] = ExchangeConfig(
                exchange_name='bybit',
                api_key=os.getenv('BYBIT_API_KEY'),
                api_secret=os.getenv('BYBIT_API_SECRET'),
                testnet=os.getenv('BYBIT_TESTNET', 'false').lower() == 'true'
            )
        
        # Telegram
        if os.getenv('TELEGRAM_BOT_TOKEN') and os.getenv('TELEGRAM_CHAT_ID'):
            self.telegram = TelegramConfig(
                bot_token=os.getenv('TELEGRAM_BOT_TOKEN'),
                chat_id=os.getenv('TELEGRAM_CHAT_ID')
            )
        
        # On-Chain API
        self.onchain = OnChainConfig(
            provider=os.getenv('ONCHAIN_PROVIDER', 'coingecko'),
            api_key=os.getenv('ONCHAIN_API_KEY')
        )
    
    def add_exchange(self, config: ExchangeConfig):
        """添加交易所配置"""
        self.exchanges[config.exchange_name] = config
    
    def get_exchange(self, name: str) -> Optional[ExchangeConfig]:
        """获取交易所配置"""
        return self.exchanges.get(name)
    
    def remove_exchange(self, name: str):
        """删除交易所配置"""
        if name in self.exchanges:
            del self.exchanges[name]
    
    def get_ccxt_exchange(self, name: str) -> Optional[ccxt.Exchange]:
        """创建CCXT交易所实例"""
        config = self.get_exchange(name)
        if not config or not config.enabled:
            return None
        
        try:
            exchange_class = getattr(ccxt, name)
            exchange_config = {
                'apiKey': config.api_key,
                'secret': config.api_secret,
                'enableRateLimit': True,
            }
            
            # OKX需要password
            if name == 'okx' and config.password:
                exchange_config['password'] = config.password
            
            # Testnet配置
            if config.testnet:
                if name == 'binance':
                    exchange_config['options'] = {'defaultType': 'future'}
                    exchange_config['urls'] = {'api': 'https://testnet.binancefuture.com'}
                elif name == 'bybit':
                    exchange_config['urls'] = {'api': 'https://api-testnet.bybit.com'}
            
            return exchange_class(exchange_config)
        except Exception as e:
            print(f"创建{name}交易所实例失败: {e}")
            return None
    
    def test_exchange_connection(self, name: str) -> tuple[bool, str]:
        """测试交易所连接"""
        exchange = self.get_ccxt_exchange(name)
        if not exchange:
            return False, f"{name} 配置不存在或已禁用"
        
        try:
            # 尝试获取余额来测试连接
            balance = exchange.fetch_balance()
            return True, f"✅ {name} 连接成功"
        except ccxt.AuthenticationError:
            return False, f"❌ {name} 认证失败 - API密钥无效"
        except ccxt.NetworkError as e:
            return False, f"❌ {name} 网络错误: {str(e)}"
        except Exception as e:
            return False, f"❌ {name} 连接失败: {str(e)}"
    
    def get_enabled_exchanges(self) -> list[str]:
        """获取已启用的交易所列表"""
        return [name for name, config in self.exchanges.items() if config.enabled]
    
    def has_any_exchange(self) -> bool:
        """检查是否配置了任何交易所"""
        return len(self.exchanges) > 0
    
    def get_status_summary(self) -> dict:
        """获取所有API的状态摘要"""
        return {
            'exchanges': {
                'configured': len(self.exchanges),
                'enabled': len(self.get_enabled_exchanges()),
                'list': list(self.exchanges.keys())
            },
            'telegram': {
                'configured': self.telegram is not None,
                'enabled': self.telegram.enabled if self.telegram else False
            },
            'onchain': {
                'configured': self.onchain is not None,
                'provider': self.onchain.provider if self.onchain else None
            }
        }
    
    def export_config(self, include_secrets: bool = False) -> dict:
        """导出配置（可选择是否包含敏感信息）"""
        config = {
            'exchanges': {},
            'telegram': None,
            'onchain': None
        }
        
        for name, exc_config in self.exchanges.items():
            data = asdict(exc_config)
            if not include_secrets:
                data['api_key'] = '***' if exc_config.api_key else None
                data['api_secret'] = '***' if exc_config.api_secret else None
                data['password'] = '***' if exc_config.password else None
            config['exchanges'][name] = data
        
        if self.telegram:
            data = asdict(self.telegram)
            if not include_secrets:
                data['bot_token'] = '***'
                data['chat_id'] = '***'
            config['telegram'] = data
        
        if self.onchain:
            data = asdict(self.onchain)
            if not include_secrets and self.onchain.api_key:
                data['api_key'] = '***'
            config['onchain'] = data
        
        return config
