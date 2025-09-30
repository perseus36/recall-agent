"""
Demo script for Recall Trading Agent
Bu script agent'ın nasıl çalıştığını gösterir (gerçek API çağrıları yapmadan)
"""

import os
import sys
import time
import logging
import numpy as np
from datetime import datetime
from typing import List, Dict

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from trading_strategies import (
    MomentumStrategy, 
    MeanReversionStrategy, 
    MACDStrategy, 
    StrategyCombiner, 
    RiskManager
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DemoAgent:
    """Demo version of the trading agent for demonstration purposes"""
    
    def __init__(self):
        # Initialize strategies
        self.momentum_strategy = MomentumStrategy()
        self.mean_reversion_strategy = MeanReversionStrategy()
        self.macd_strategy = MACDStrategy()
        
        # Combine strategies
        self.strategy_combiner = StrategyCombiner(
            strategies=[self.momentum_strategy, self.mean_reversion_strategy, self.macd_strategy],
            weights=[0.4, 0.3, 0.3]
        )
        
        # Risk management
        self.risk_manager = RiskManager(
            max_risk_per_trade=0.02,
            max_portfolio_risk=0.1
        )
        
        # Demo state
        self.portfolio_value = 10000  # Demo portfolio value
        self.positions = {}
        self.trade_history = []
        
        logger.info("Demo agent initialized")

    def generate_realistic_price_data(self, initial_price: float = 1.0, periods: int = 100) -> List[float]:
        """Generate realistic price data for demo purposes"""
        np.random.seed(42)  # For reproducible results
        
        prices = [initial_price]
        
        for i in range(periods - 1):
            # Add some trend and volatility
            trend = 0.0001 * np.sin(i * 0.1)  # Small trending component
            volatility = np.random.normal(0, 0.02)  # 2% daily volatility
            noise = np.random.normal(0, 0.005)  # Random noise
            
            change = trend + volatility + noise
            new_price = prices[-1] * (1 + change)
            
            # Ensure price stays positive
            new_price = max(new_price, 0.01)
            prices.append(new_price)
        
        return prices

    def demo_individual_strategies(self, prices: List[float]):
        """Demo individual trading strategies"""
        logger.info("\n" + "="*60)
        logger.info("INDIVIDUAL STRATEGY ANALYSIS")
        logger.info("="*60)
        
        # Test each strategy
        strategies = [
            ("Momentum Strategy", self.momentum_strategy),
            ("Mean Reversion Strategy", self.mean_reversion_strategy),
            ("MACD Strategy", self.macd_strategy)
        ]
        
        for name, strategy in strategies:
            try:
                result = strategy.analyze(prices)
                logger.info(f"\n📊 {name}:")
                logger.info(f"   Signal: {result['signal'].upper()}")
                logger.info(f"   Confidence: {result['confidence']:.2f}")
                logger.info(f"   Reason: {result['reason']}")
                
            except Exception as e:
                logger.error(f"❌ {name} failed: {e}")

    def demo_combined_strategy(self, prices: List[float]):
        """Demo combined strategy analysis"""
        logger.info("\n" + "="*60)
        logger.info("COMBINED STRATEGY ANALYSIS")
        logger.info("="*60)
        
        try:
            result = self.strategy_combiner.analyze(prices)
            
            logger.info(f"\n🎯 Combined Analysis:")
            logger.info(f"   Final Signal: {result['signal'].upper()}")
            logger.info(f"   Combined Confidence: {result['confidence']:.2f}")
            logger.info(f"   Analysis Reason: {result['reason']}")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Combined strategy failed: {e}")
            return None

    def demo_risk_management(self, trade_confidence: float, current_price: float):
        """Demo risk management calculations"""
        logger.info("\n" + "="*60)
        logger.info("RISK MANAGEMENT DEMO")
        logger.info("="*60)
        
        stop_loss_distance = 0.05  # 5% stop loss
        
        position_size = self.risk_manager.calculate_position_size(
            portfolio_value=self.portfolio_value,
            trade_confidence=trade_confidence,
            stop_loss_distance=stop_loss_distance
        )
        
        logger.info(f"\n💰 Risk Management Calculations:")
        logger.info(f"   Portfolio Value: ${self.portfolio_value:,.2f}")
        logger.info(f"   Trade Confidence: {trade_confidence:.2f}")
        logger.info(f"   Stop Loss Distance: {stop_loss_distance:.1%}")
        logger.info(f"   Calculated Position Size: ${position_size:,.2f}")
        logger.info(f"   Position as % of Portfolio: {(position_size/self.portfolio_value)*100:.1f}%")
        
        # Demo stop loss and take profit
        entry_price = current_price
        stop_loss_price = entry_price * (1 - stop_loss_distance)
        take_profit_price = entry_price * 1.10  # 10% take profit
        
        logger.info(f"\n📈 Position Targets:")
        logger.info(f"   Entry Price: ${entry_price:.4f}")
        logger.info(f"   Stop Loss: ${stop_loss_price:.4f}")
        logger.info(f"   Take Profit: ${take_profit_price:.4f}")
        
        return {
            "position_size": position_size,
            "entry_price": entry_price,
            "stop_loss": stop_loss_price,
            "take_profit": take_profit_price
        }

    def demo_trading_scenario(self):
        """Demo a complete trading scenario"""
        logger.info("\n" + "="*60)
        logger.info("COMPLETE TRADING SCENARIO DEMO")
        logger.info("="*60)
        
        # Generate price data
        prices = self.generate_realistic_price_data(initial_price=1.0, periods=100)
        
        logger.info(f"\n📊 Generated {len(prices)} price points")
        logger.info(f"   Starting Price: ${prices[0]:.4f}")
        logger.info(f"   Ending Price: ${prices[-1]:.4f}")
        logger.info(f"   Price Change: {((prices[-1]/prices[0])-1)*100:+.2f}%")
        
        # Analyze with combined strategy
        analysis = self.demo_combined_strategy(prices)
        
        if analysis and analysis["signal"] != "hold":
            # Demo risk management
            risk_data = self.demo_risk_management(
                trade_confidence=analysis["confidence"],
                current_price=prices[-1]
            )
            
            # Simulate trade execution
            logger.info(f"\n🚀 Trade Execution Simulation:")
            
            if analysis["signal"] == "buy":
                logger.info(f"   Action: BUY ${risk_data['position_size']:,.2f} worth of tokens")
                logger.info(f"   Entry Price: ${risk_data['entry_price']:.4f}")
                logger.info(f"   Stop Loss: ${risk_data['stop_loss']:.4f}")
                logger.info(f"   Take Profit: ${risk_data['take_profit']:.4f}")
                
                # Simulate position
                self.positions["demo_position"] = {
                    "entry_price": risk_data["entry_price"],
                    "amount": risk_data["position_size"],
                    "timestamp": datetime.now(),
                    "stop_loss": risk_data["stop_loss"],
                    "take_profit": risk_data["take_profit"]
                }
                
            elif analysis["signal"] == "sell":
                logger.info(f"   Action: SELL position (if exists)")
                
        else:
            logger.info(f"\n⏸️ No trading signal generated - holding position")

    def demo_performance_metrics(self):
        """Demo performance tracking"""
        logger.info("\n" + "="*60)
        logger.info("PERFORMANCE METRICS DEMO")
        logger.info("="*60)
        
        # Simulate some trade history
        demo_trades = [
            {"timestamp": "2024-01-01 10:00", "action": "BUY", "amount": 1000, "price": 1.0, "pnl": 0},
            {"timestamp": "2024-01-01 14:00", "action": "SELL", "amount": 1000, "price": 1.05, "pnl": 50},
            {"timestamp": "2024-01-02 09:00", "action": "BUY", "amount": 1050, "price": 1.02, "pnl": 0},
            {"timestamp": "2024-01-02 16:00", "action": "SELL", "amount": 1050, "price": 0.98, "pnl": -42},
        ]
        
        total_pnl = sum(trade["pnl"] for trade in demo_trades)
        win_rate = len([t for t in demo_trades if t["pnl"] > 0]) / len(demo_trades)
        
        logger.info(f"\n📈 Simulated Performance:")
        logger.info(f"   Total Trades: {len(demo_trades)}")
        logger.info(f"   Total P&L: ${total_pnl:,.2f}")
        logger.info(f"   Win Rate: {win_rate:.1%}")
        logger.info(f"   Average Trade: ${total_pnl/len(demo_trades):,.2f}")
        
        logger.info(f"\n📋 Recent Trades:")
        for trade in demo_trades[-3:]:  # Show last 3 trades
            pnl_str = f"+${trade['pnl']}" if trade['pnl'] >= 0 else f"-${abs(trade['pnl'])}"
            logger.info(f"   {trade['timestamp']}: {trade['action']} ${trade['amount']} @ ${trade['price']} → {pnl_str}")

    def run_complete_demo(self):
        """Run the complete demo"""
        logger.info("🎬 RECALL TRADING AGENT DEMO")
        logger.info("="*60)
        logger.info("Bu demo gerçek API çağrıları yapmadan agent'ın nasıl çalıştığını gösterir.")
        logger.info("="*60)
        
        try:
            # Demo individual strategies
            prices = self.generate_realistic_price_data()
            self.demo_individual_strategies(prices)
            
            # Demo combined strategy
            self.demo_combined_strategy(prices)
            
            # Demo trading scenario
            self.demo_trading_scenario()
            
            # Demo performance metrics
            self.demo_performance_metrics()
            
            logger.info("\n" + "="*60)
            logger.info("🎉 DEMO COMPLETED SUCCESSFULLY!")
            logger.info("="*60)
            
            logger.info("\n📚 Next Steps:")
            logger.info("1. Get your API key from Recall platform")
            logger.info("2. Configure .env file with your API key")
            logger.info("3. Run tests: python test_agent.py")
            logger.info("4. Start live trading: python recall_trading_agent.py")
            
        except Exception as e:
            logger.error(f"❌ Demo failed: {e}")
            return False
        
        return True

def main():
    """Main demo function"""
    demo = DemoAgent()
    return demo.run_complete_demo()

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

