"""
Advanced Trading Strategies for Recall Trading Agent
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class TechnicalAnalysis:
    """Technical analysis indicators and signals"""
    
    @staticmethod
    def calculate_sma(prices: List[float], period: int) -> List[float]:
        """Calculate Simple Moving Average"""
        if len(prices) < period:
            return [0] * len(prices)
        
        sma = []
        for i in range(len(prices)):
            if i < period - 1:
                sma.append(0)
            else:
                sma.append(np.mean(prices[i-period+1:i+1]))
        return sma
    
    @staticmethod
    def calculate_ema(prices: List[float], period: int) -> List[float]:
        """Calculate Exponential Moving Average"""
        if len(prices) < period:
            return [0] * len(prices)
        
        multiplier = 2 / (period + 1)
        ema = [0] * len(prices)
        ema[period-1] = np.mean(prices[:period])
        
        for i in range(period, len(prices)):
            ema[i] = (prices[i] * multiplier) + (ema[i-1] * (1 - multiplier))
        
        return ema
    
    @staticmethod
    def calculate_rsi(prices: List[float], period: int = 14) -> List[float]:
        """Calculate Relative Strength Index"""
        if len(prices) < period + 1:
            return [50] * len(prices)
        
        deltas = np.diff(prices)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        
        rsi = [50] * len(prices)
        
        for i in range(period, len(prices)):
            avg_gain = np.mean(gains[i-period:i])
            avg_loss = np.mean(losses[i-period:i])
            
            if avg_loss == 0:
                rsi[i] = 100
            else:
                rs = avg_gain / avg_loss
                rsi[i] = 100 - (100 / (1 + rs))
        
        return rsi
    
    @staticmethod
    def calculate_bollinger_bands(prices: List[float], period: int = 20, std_dev: float = 2) -> Dict:
        """Calculate Bollinger Bands"""
        if len(prices) < period:
            return {"upper": [0] * len(prices), "middle": [0] * len(prices), "lower": [0] * len(prices)}
        
        sma = TechnicalAnalysis.calculate_sma(prices, period)
        upper = []
        lower = []
        
        for i in range(len(prices)):
            if i < period - 1:
                upper.append(0)
                lower.append(0)
            else:
                std = np.std(prices[i-period+1:i+1])
                upper.append(sma[i] + (std_dev * std))
                lower.append(sma[i] - (std_dev * std))
        
        return {
            "upper": upper,
            "middle": sma,
            "lower": lower
        }
    
    @staticmethod
    def calculate_macd(prices: List[float], fast: int = 12, slow: int = 26, signal: int = 9) -> Dict:
        """Calculate MACD indicator"""
        if len(prices) < slow:
            return {"macd": [0] * len(prices), "signal": [0] * len(prices), "histogram": [0] * len(prices)}
        
        ema_fast = TechnicalAnalysis.calculate_ema(prices, fast)
        ema_slow = TechnicalAnalysis.calculate_ema(prices, slow)
        
        macd = [fast_val - slow_val for fast_val, slow_val in zip(ema_fast, ema_slow)]
        macd_signal = TechnicalAnalysis.calculate_ema(macd, signal)
        histogram = [m - s for m, s in zip(macd, macd_signal)]
        
        return {
            "macd": macd,
            "signal": macd_signal,
            "histogram": histogram
        }

class MomentumStrategy:
    """Momentum-based trading strategy"""
    
    def __init__(self, rsi_period: int = 14, sma_period: int = 20):
        self.rsi_period = rsi_period
        self.sma_period = sma_period
    
    def analyze(self, prices: List[float]) -> Dict:
        """Analyze momentum signals"""
        if len(prices) < max(self.rsi_period, self.sma_period):
            return {"signal": "hold", "confidence": 0, "reason": "Insufficient data"}
        
        # Calculate indicators
        rsi = TechnicalAnalysis.calculate_rsi(prices, self.rsi_period)
        sma = TechnicalAnalysis.calculate_sma(prices, self.sma_period)
        
        current_price = prices[-1]
        current_rsi = rsi[-1]
        current_sma = sma[-1]
        
        # Momentum signals
        signals = []
        
        # RSI signals
        if current_rsi < 30:
            signals.append({"type": "buy", "strength": 0.7, "reason": "RSI oversold"})
        elif current_rsi > 70:
            signals.append({"type": "sell", "strength": 0.7, "reason": "RSI overbought"})
        
        # Price vs SMA
        if current_price > current_sma * 1.02:
            signals.append({"type": "buy", "strength": 0.5, "reason": "Price above SMA"})
        elif current_price < current_sma * 0.98:
            signals.append({"type": "sell", "strength": 0.5, "reason": "Price below SMA"})
        
        # Determine final signal
        if not signals:
            return {"signal": "hold", "confidence": 0, "reason": "No clear signals"}
        
        buy_signals = [s for s in signals if s["type"] == "buy"]
        sell_signals = [s for s in signals if s["type"] == "sell"]
        
        if buy_signals and len(buy_signals) > len(sell_signals):
            confidence = np.mean([s["strength"] for s in buy_signals])
            return {"signal": "buy", "confidence": confidence, "reason": "Momentum bullish"}
        elif sell_signals and len(sell_signals) > len(buy_signals):
            confidence = np.mean([s["strength"] for s in sell_signals])
            return {"signal": "sell", "confidence": confidence, "reason": "Momentum bearish"}
        else:
            return {"signal": "hold", "confidence": 0, "reason": "Mixed signals"}

class MeanReversionStrategy:
    """Mean reversion trading strategy"""
    
    def __init__(self, bb_period: int = 20, bb_std: float = 2):
        self.bb_period = bb_period
        self.bb_std = bb_std
    
    def analyze(self, prices: List[float]) -> Dict:
        """Analyze mean reversion signals"""
        if len(prices) < self.bb_period:
            return {"signal": "hold", "confidence": 0, "reason": "Insufficient data"}
        
        # Calculate Bollinger Bands
        bb = TechnicalAnalysis.calculate_bollinger_bands(prices, self.bb_period, self.bb_std)
        
        current_price = prices[-1]
        upper_band = bb["upper"][-1]
        lower_band = bb["lower"][-1]
        middle_band = bb["middle"][-1]
        
        # Mean reversion signals
        if current_price <= lower_band:
            # Price at or below lower band - potential buy signal
            confidence = min(0.8, (lower_band - current_price) / lower_band * 2)
            return {"signal": "buy", "confidence": confidence, "reason": "Price at lower Bollinger Band"}
        
        elif current_price >= upper_band:
            # Price at or above upper band - potential sell signal
            confidence = min(0.8, (current_price - upper_band) / upper_band * 2)
            return {"signal": "sell", "confidence": confidence, "reason": "Price at upper Bollinger Band"}
        
        else:
            return {"signal": "hold", "confidence": 0, "reason": "Price within normal range"}

class MACDStrategy:
    """MACD-based trading strategy"""
    
    def __init__(self, fast: int = 12, slow: int = 26, signal: int = 9):
        self.fast = fast
        self.slow = slow
        self.signal = signal
    
    def analyze(self, prices: List[float]) -> Dict:
        """Analyze MACD signals"""
        if len(prices) < self.slow + self.signal:
            return {"signal": "hold", "confidence": 0, "reason": "Insufficient data"}
        
        # Calculate MACD
        macd_data = TechnicalAnalysis.calculate_macd(prices, self.fast, self.slow, self.signal)
        
        macd = macd_data["macd"][-1]
        signal_line = macd_data["signal"][-1]
        histogram = macd_data["histogram"][-1]
        prev_histogram = macd_data["histogram"][-2] if len(macd_data["histogram"]) > 1 else 0
        
        # MACD signals
        signals = []
        
        # MACD crossover
        if macd > signal_line and histogram > 0:
            signals.append({"type": "buy", "strength": 0.6, "reason": "MACD bullish crossover"})
        elif macd < signal_line and histogram < 0:
            signals.append({"type": "sell", "strength": 0.6, "reason": "MACD bearish crossover"})
        
        # Histogram momentum
        if histogram > prev_histogram and histogram > 0:
            signals.append({"type": "buy", "strength": 0.4, "reason": "MACD histogram increasing"})
        elif histogram < prev_histogram and histogram < 0:
            signals.append({"type": "sell", "strength": 0.4, "reason": "MACD histogram decreasing"})
        
        # Determine final signal
        if not signals:
            return {"signal": "hold", "confidence": 0, "reason": "No MACD signals"}
        
        buy_signals = [s for s in signals if s["type"] == "buy"]
        sell_signals = [s for s in signals if s["type"] == "sell"]
        
        if buy_signals and len(buy_signals) > len(sell_signals):
            confidence = np.mean([s["strength"] for s in buy_signals])
            return {"signal": "buy", "confidence": confidence, "reason": "MACD bullish"}
        elif sell_signals and len(sell_signals) > len(buy_signals):
            confidence = np.mean([s["strength"] for s in sell_signals])
            return {"signal": "sell", "confidence": confidence, "reason": "MACD bearish"}
        else:
            return {"signal": "hold", "confidence": 0, "reason": "Mixed MACD signals"}

class RiskManager:
    """Risk management and position sizing"""
    
    def __init__(self, max_risk_per_trade: float = 0.02, max_portfolio_risk: float = 0.1):
        self.max_risk_per_trade = max_risk_per_trade
        self.max_portfolio_risk = max_portfolio_risk
    
    def calculate_position_size(self, portfolio_value: float, trade_confidence: float, 
                              stop_loss_distance: float) -> float:
        """Calculate appropriate position size based on risk parameters"""
        
        # Base position size from confidence
        base_size = portfolio_value * trade_confidence * 0.1
        
        # Adjust for stop loss distance
        risk_adjusted_size = (self.max_risk_per_trade * portfolio_value) / stop_loss_distance
        
        # Use the smaller of the two
        position_size = min(base_size, risk_adjusted_size)
        
        # Ensure we don't exceed portfolio limits
        max_position = portfolio_value * 0.2  # Max 20% of portfolio per position
        position_size = min(position_size, max_position)
        
        return max(0, position_size)
    
    def should_take_profit(self, entry_price: float, current_price: float, 
                          take_profit_pct: float = 0.10) -> bool:
        """Check if we should take profits"""
        if entry_price == 0:
            return False
        
        profit_pct = (current_price - entry_price) / entry_price
        return profit_pct >= take_profit_pct
    
    def should_stop_loss(self, entry_price: float, current_price: float, 
                        stop_loss_pct: float = 0.05) -> bool:
        """Check if we should stop loss"""
        if entry_price == 0:
            return False
        
        loss_pct = (entry_price - current_price) / entry_price
        return loss_pct >= stop_loss_pct

class StrategyCombiner:
    """Combine multiple trading strategies for better signals"""
    
    def __init__(self, strategies: List, weights: Optional[List[float]] = None):
        self.strategies = strategies
        self.weights = weights or [1.0] * len(strategies)
        
        # Normalize weights
        total_weight = sum(self.weights)
        self.weights = [w / total_weight for w in self.weights]
    
    def analyze(self, prices: List[float]) -> Dict:
        """Combine analysis from all strategies"""
        results = []
        
        for strategy in self.strategies:
            try:
                result = strategy.analyze(prices)
                results.append(result)
            except Exception as e:
                logger.error(f"Strategy analysis failed: {e}")
                continue
        
        if not results:
            return {"signal": "hold", "confidence": 0, "reason": "All strategies failed"}
        
        # Combine signals
        buy_confidence = 0
        sell_confidence = 0
        
        for i, result in enumerate(results):
            weight = self.weights[i] if i < len(self.weights) else 1.0
            
            if result["signal"] == "buy":
                buy_confidence += result["confidence"] * weight
            elif result["signal"] == "sell":
                sell_confidence += result["confidence"] * weight
        
        # Determine final signal
        if buy_confidence > sell_confidence and buy_confidence > 0.3:
            return {
                "signal": "buy",
                "confidence": buy_confidence,
                "reason": f"Combined bullish signal (confidence: {buy_confidence:.2f})"
            }
        elif sell_confidence > buy_confidence and sell_confidence > 0.3:
            return {
                "signal": "sell",
                "confidence": sell_confidence,
                "reason": f"Combined bearish signal (confidence: {sell_confidence:.2f})"
            }
        else:
            return {
                "signal": "hold",
                "confidence": 0,
                "reason": "No clear combined signal"
            }

