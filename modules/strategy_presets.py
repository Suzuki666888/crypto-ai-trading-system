import json
import os
from datetime import datetime
from typing import Dict, Any, List

class StrategyPresetManager:
    def __init__(self, presets_dir: str = "strategy_presets"):
        self.presets_dir = presets_dir
        if not os.path.exists(presets_dir):
            os.makedirs(presets_dir)
    
    def save_preset(self, name: str, strategy_type: str, parameters: Dict[str, Any]) -> bool:
        try:
            preset = {
                "name": name,
                "strategy_type": strategy_type,
                "parameters": parameters,
                "created_at": datetime.now().isoformat(),
                "version": "1.0"
            }
            
            filename = f"{name.replace(' ', '_').lower()}.json"
            filepath = os.path.join(self.presets_dir, filename)
            
            with open(filepath, 'w') as f:
                json.dump(preset, f, indent=2)
            
            return True
        except Exception as e:
            print(f"Error saving preset: {e}")
            return False
    
    def load_preset(self, name: str) -> Dict[str, Any]:
        try:
            filename = f"{name.replace(' ', '_').lower()}.json"
            filepath = os.path.join(self.presets_dir, filename)
            
            with open(filepath, 'r') as f:
                preset = json.load(f)
            
            return preset
        except Exception as e:
            print(f"Error loading preset: {e}")
            return None
    
    def list_presets(self, strategy_type: str = None) -> List[Dict[str, Any]]:
        try:
            presets = []
            
            for filename in os.listdir(self.presets_dir):
                if filename.endswith('.json'):
                    filepath = os.path.join(self.presets_dir, filename)
                    with open(filepath, 'r') as f:
                        preset = json.load(f)
                        
                        if strategy_type is None or preset['strategy_type'] == strategy_type:
                            presets.append(preset)
            
            return sorted(presets, key=lambda x: x['created_at'], reverse=True)
        except Exception as e:
            print(f"Error listing presets: {e}")
            return []
    
    def delete_preset(self, name: str) -> bool:
        try:
            filename = f"{name.replace(' ', '_').lower()}.json"
            filepath = os.path.join(self.presets_dir, filename)
            
            if os.path.exists(filepath):
                os.remove(filepath)
                return True
            return False
        except Exception as e:
            print(f"Error deleting preset: {e}")
            return False
    
    def export_preset(self, name: str) -> str:
        preset = self.load_preset(name)
        if preset:
            return json.dumps(preset, indent=2)
        return None
    
    def import_preset(self, preset_json: str) -> bool:
        try:
            preset = json.loads(preset_json)
            
            if 'name' not in preset or 'strategy_type' not in preset:
                return False
            
            return self.save_preset(
                name=preset['name'],
                strategy_type=preset['strategy_type'],
                parameters=preset['parameters']
            )
        except Exception as e:
            print(f"Error importing preset: {e}")
            return False


class DefaultPresets:
    @staticmethod
    def get_conservative_volume_breakout() -> Dict[str, Any]:
        return {
            "name": "Conservative Volume Breakout",
            "strategy_type": "Volume Breakout",
            "parameters": {
                "volume_threshold": 1.5,
                "ma_period": 50
            }
        }
    
    @staticmethod
    def get_aggressive_volume_breakout() -> Dict[str, Any]:
        return {
            "name": "Aggressive Volume Breakout",
            "strategy_type": "Volume Breakout",
            "parameters": {
                "volume_threshold": 3.0,
                "ma_period": 20
            }
        }
    
    @staticmethod
    def get_conservative_mean_reversion() -> Dict[str, Any]:
        return {
            "name": "Conservative Mean Reversion",
            "strategy_type": "Mean Reversion",
            "parameters": {
                "bb_period": 20,
                "bb_std": 2
            }
        }
    
    @staticmethod
    def get_aggressive_mean_reversion() -> Dict[str, Any]:
        return {
            "name": "Aggressive Mean Reversion",
            "strategy_type": "Mean Reversion",
            "parameters": {
                "bb_period": 15,
                "bb_std": 2.5
            }
        }
    
    @staticmethod
    def get_conservative_trend_following() -> Dict[str, Any]:
        return {
            "name": "Conservative Trend Following",
            "strategy_type": "Trend Following",
            "parameters": {
                "fast_ma": 50,
                "slow_ma": 200
            }
        }
    
    @staticmethod
    def get_aggressive_trend_following() -> Dict[str, Any]:
        return {
            "name": "Aggressive Trend Following",
            "strategy_type": "Trend Following",
            "parameters": {
                "fast_ma": 10,
                "slow_ma": 30
            }
        }
    
    @staticmethod
    def initialize_defaults(manager: StrategyPresetManager):
        defaults = [
            DefaultPresets.get_conservative_volume_breakout(),
            DefaultPresets.get_aggressive_volume_breakout(),
            DefaultPresets.get_conservative_mean_reversion(),
            DefaultPresets.get_aggressive_mean_reversion(),
            DefaultPresets.get_conservative_trend_following(),
            DefaultPresets.get_aggressive_trend_following()
        ]
        
        for preset in defaults:
            manager.save_preset(
                name=preset['name'],
                strategy_type=preset['strategy_type'],
                parameters=preset['parameters']
            )
