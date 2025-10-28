import pandas as pd
import numpy as np
from sklearn.model_selection import TimeSeriesSplit, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import lightgbm as lgb
import xgboost as xgb
from typing import Dict, Tuple, List, Optional
import pickle
import json
from datetime import datetime

class MLTradingModel:
    """
    Machine Learning model for predicting price movements and generating trading signals.
    Supports LightGBM and XGBoost with feature importance analysis.
    """
    
    def __init__(self, model_type: str = 'lightgbm', task: str = 'classification'):
        self.model_type = model_type
        self.task = task
        self.model = None
        self.scaler = StandardScaler()
        self.feature_importance = None
        self.training_history = []
        self.best_params = None
        
    def prepare_features(self, df: pd.DataFrame, 
                        target_periods: int = 1,
                        feature_columns: Optional[List[str]] = None) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Prepare features and target variable for ML training.
        Target: 1 if price goes up in next N periods, 0 otherwise.
        """
        if feature_columns is None:
            exclude_cols = ['open', 'high', 'low', 'close', 'volume', 'timestamp']
            feature_columns = [col for col in df.columns if col not in exclude_cols]
        
        X = df[feature_columns].copy()
        
        if self.task == 'classification':
            future_returns = df['close'].pct_change(target_periods).shift(-target_periods)
            y = (future_returns > 0).astype(int)
        else:
            y = df['close'].pct_change(target_periods).shift(-target_periods)
        
        X = X[:-target_periods]
        y = y[:-target_periods]
        
        X = X.fillna(0).replace([np.inf, -np.inf], 0)
        y = y.fillna(0)
        
        return X, y
    
    def train(self, X_train: pd.DataFrame, y_train: pd.Series,
             X_val: Optional[pd.DataFrame] = None,
             y_val: Optional[pd.Series] = None,
             params: Optional[Dict] = None) -> Dict:
        """
        Train the ML model with optional hyperparameter tuning.
        """
        X_train_scaled = self.scaler.fit_transform(X_train)
        
        if params is None:
            params = self._get_default_params()
        
        if self.model_type == 'lightgbm':
            if self.task == 'classification':
                self.model = lgb.LGBMClassifier(**params)
            else:
                self.model = lgb.LGBMRegressor(**params)
        else:
            if self.task == 'classification':
                self.model = xgb.XGBClassifier(**params)
            else:
                self.model = xgb.XGBRegressor(**params)
        
        if X_val is not None and y_val is not None:
            X_val_scaled = self.scaler.transform(X_val)
            
            if self.model_type == 'lightgbm':
                self.model.fit(
                    X_train_scaled, y_train,
                    eval_set=[(X_val_scaled, y_val)],
                    callbacks=[lgb.early_stopping(50), lgb.log_evaluation(50)]
                )
            else:
                self.model.fit(
                    X_train_scaled, y_train,
                    eval_set=[(X_val_scaled, y_val)],
                    verbose=50
                )
        else:
            self.model.fit(X_train_scaled, y_train)
        
        self.feature_importance = pd.DataFrame({
            'feature': X_train.columns,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        training_metrics = {
            'timestamp': datetime.now().isoformat(),
            'model_type': self.model_type,
            'n_features': X_train.shape[1],
            'n_samples': X_train.shape[0]
        }
        
        self.training_history.append(training_metrics)
        
        return training_metrics
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """
        Make predictions on new data.
        """
        if self.model is None:
            raise ValueError("Model not trained yet. Call train() first.")
        
        X_scaled = self.scaler.transform(X)
        
        if self.task == 'classification':
            return self.model.predict_proba(X_scaled)[:, 1]
        else:
            return self.model.predict(X_scaled)
    
    def predict_signal(self, X: pd.DataFrame, threshold: float = 0.5) -> pd.Series:
        """
        Generate trading signals based on predictions.
        Returns: 1 for buy, -1 for sell, 0 for hold
        """
        predictions = self.predict(X)
        
        signals = pd.Series(0, index=X.index)
        signals[predictions > (0.5 + threshold)] = 1
        signals[predictions < (0.5 - threshold)] = -1
        
        return signals
    
    def evaluate(self, X_test: pd.DataFrame, y_test: pd.Series) -> Dict:
        """
        Evaluate model performance on test data.
        """
        X_test_scaled = self.scaler.transform(X_test)
        
        if self.task == 'classification':
            y_pred = self.model.predict(X_test_scaled)
            
            metrics = {
                'accuracy': accuracy_score(y_test, y_pred),
                'precision': precision_score(y_test, y_pred, zero_division=0),
                'recall': recall_score(y_test, y_pred, zero_division=0),
                'f1_score': f1_score(y_test, y_pred, zero_division=0)
            }
        else:
            y_pred = self.model.predict(X_test_scaled)
            
            mse = np.mean((y_test - y_pred) ** 2)
            mae = np.mean(np.abs(y_test - y_pred))
            
            metrics = {
                'mse': mse,
                'rmse': np.sqrt(mse),
                'mae': mae,
                'r2_score': self.model.score(X_test_scaled, y_test)
            }
        
        return metrics
    
    def hyperparameter_tuning(self, X_train: pd.DataFrame, y_train: pd.Series,
                             cv_splits: int = 5) -> Dict:
        """
        Perform hyperparameter tuning using GridSearchCV with time series cross-validation.
        """
        param_grid = self._get_param_grid()
        
        tscv = TimeSeriesSplit(n_splits=cv_splits)
        
        X_train_scaled = self.scaler.fit_transform(X_train)
        
        if self.model_type == 'lightgbm':
            base_model = lgb.LGBMClassifier() if self.task == 'classification' else lgb.LGBMRegressor()
        else:
            base_model = xgb.XGBClassifier() if self.task == 'classification' else xgb.XGBRegressor()
        
        grid_search = GridSearchCV(
            base_model,
            param_grid,
            cv=tscv,
            scoring='accuracy' if self.task == 'classification' else 'neg_mean_squared_error',
            n_jobs=-1,
            verbose=1
        )
        
        grid_search.fit(X_train_scaled, y_train)
        
        self.best_params = grid_search.best_params_
        self.model = grid_search.best_estimator_
        
        return {
            'best_params': self.best_params,
            'best_score': grid_search.best_score_,
            'cv_results': grid_search.cv_results_
        }
    
    def get_feature_importance(self, top_n: int = 20) -> pd.DataFrame:
        """
        Get top N most important features.
        """
        if self.feature_importance is None:
            raise ValueError("Model not trained yet.")
        
        return self.feature_importance.head(top_n)
    
    def save_model(self, filepath: str):
        """
        Save trained model to disk.
        """
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'model_type': self.model_type,
            'task': self.task,
            'feature_importance': self.feature_importance,
            'best_params': self.best_params,
            'training_history': self.training_history
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
    
    def load_model(self, filepath: str):
        """
        Load trained model from disk.
        """
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.model_type = model_data['model_type']
        self.task = model_data['task']
        self.feature_importance = model_data['feature_importance']
        self.best_params = model_data.get('best_params')
        self.training_history = model_data.get('training_history', [])
    
    def _get_default_params(self) -> Dict:
        """
        Get default hyperparameters for the model.
        """
        if self.model_type == 'lightgbm':
            return {
                'n_estimators': 100,
                'learning_rate': 0.05,
                'max_depth': 7,
                'num_leaves': 31,
                'min_child_samples': 20,
                'subsample': 0.8,
                'colsample_bytree': 0.8,
                'random_state': 42,
                'verbose': -1
            }
        else:
            return {
                'n_estimators': 100,
                'learning_rate': 0.05,
                'max_depth': 7,
                'subsample': 0.8,
                'colsample_bytree': 0.8,
                'random_state': 42
            }
    
    def _get_param_grid(self) -> Dict:
        """
        Get parameter grid for hyperparameter tuning.
        """
        if self.model_type == 'lightgbm':
            return {
                'n_estimators': [50, 100, 200],
                'learning_rate': [0.01, 0.05, 0.1],
                'max_depth': [5, 7, 9],
                'num_leaves': [15, 31, 63]
            }
        else:
            return {
                'n_estimators': [50, 100, 200],
                'learning_rate': [0.01, 0.05, 0.1],
                'max_depth': [5, 7, 9]
            }


class MLStrategy:
    """
    Trading strategy that combines ML predictions with traditional technical analysis.
    """
    
    def __init__(self, ml_model: MLTradingModel, confidence_threshold: float = 0.6):
        self.ml_model = ml_model
        self.confidence_threshold = confidence_threshold
        self.name = "ML-Enhanced Strategy"
    
    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        """
        Generate trading signals using ML predictions.
        """
        feature_columns = [col for col in df.columns 
                          if col not in ['open', 'high', 'low', 'close', 'volume', 'timestamp']]
        
        X = df[feature_columns]
        
        predictions = self.ml_model.predict(X)
        
        signals = pd.Series(0, index=df.index)
        
        signals[predictions > (0.5 + self.confidence_threshold)] = 1
        signals[predictions < (0.5 - self.confidence_threshold)] = -1
        
        return signals
    
    def generate_positions(self, df: pd.DataFrame) -> pd.Series:
        """
        Generate position signals for backtesting.
        """
        signals = self.generate_signals(df)
        
        positions = signals.replace(0, np.nan).ffill().fillna(0)
        
        return positions
