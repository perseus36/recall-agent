"""
Test script for Recall Trading Agent
"""

import os
import sys
import time
import logging
from dotenv import load_dotenv
from recall_trading_agent import RecallTradingAgent, TradingConfig

# Configure logging for testing
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_api_connection():
    """Test basic API connection"""
    logger.info("Testing API connection...")
    
    load_dotenv()
    api_key = os.getenv("RECALL_API_KEY")
    
    if not api_key:
        logger.error("RECALL_API_KEY not found in environment variables")
        logger.info("Please create a .env file with your API key")
        return False
    
    config = TradingConfig(api_key=api_key)
    agent = RecallTradingAgent(config)
    
    try:
        portfolio = agent.get_portfolio()
        logger.info("✅ API connection successful")
        logger.info(f"Portfolio: {portfolio}")
        return True
    except Exception as e:
        logger.error(f"❌ API connection failed: {e}")
        return False

def test_price_data():
    """Test price data retrieval"""
    logger.info("Testing price data retrieval...")
    
    load_dotenv()
    api_key = os.getenv("RECALL_API_KEY")
    
    if not api_key:
        logger.error("RECALL_API_KEY not found")
        return False
    
    config = TradingConfig(api_key=api_key)
    agent = RecallTradingAgent(config)
    
    try:
        # Test USDC to WETH price
        price_data = agent.get_price_data(
            agent.tokens['USDC'].address,
            agent.tokens['WETH'].address
        )
        
        if price_data:
            logger.info("✅ Price data retrieval successful")
            logger.info(f"Price data: {price_data}")
            return True
        else:
            logger.error("❌ No price data returned")
            return False
            
    except Exception as e:
        logger.error(f"❌ Price data test failed: {e}")
        return False

def test_trading_strategies():
    """Test trading strategy analysis"""
    logger.info("Testing trading strategies...")
    
    # Create dummy price data
    import numpy as np
    
    # Generate sample price data
    np.random.seed(42)
    base_price = 1.0
    prices = [base_price]
    
    for i in range(50):
        change = np.random.normal(0, 0.01)  # 1% volatility
        new_price = prices[-1] * (1 + change)
        prices.append(new_price)
    
    # Test strategies
    from trading_strategies import MomentumStrategy, MeanReversionStrategy, MACDStrategy, StrategyCombiner
    
    momentum = MomentumStrategy()
    mean_reversion = MeanReversionStrategy()
    macd = MACDStrategy()
    combiner = StrategyCombiner([momentum, mean_reversion, macd])
    
    try:
        # Test individual strategies
        momentum_result = momentum.analyze(prices)
        logger.info(f"Momentum strategy: {momentum_result}")
        
        mean_reversion_result = mean_reversion.analyze(prices)
        logger.info(f"Mean reversion strategy: {mean_reversion_result}")
        
        macd_result = macd.analyze(prices)
        logger.info(f"MACD strategy: {macd_result}")
        
        # Test combined strategy
        combined_result = combiner.analyze(prices)
        logger.info(f"Combined strategy: {combined_result}")
        
        logger.info("✅ Trading strategies test successful")
        return True
        
    except Exception as e:
        logger.error(f"❌ Trading strategies test failed: {e}")
        return False

def test_sandbox_trade():
    """Test a small sandbox trade (if API key is available)"""
    logger.info("Testing sandbox trade...")
    
    load_dotenv()
    api_key = os.getenv("RECALL_API_KEY")
    
    if not api_key or "pk_live_" not in api_key:
        logger.warning("⚠️ No valid API key found, skipping sandbox trade test")
        return True
    
    config = TradingConfig(api_key=api_key)
    agent = RecallTradingAgent(config)
    
    try:
        # Execute a small test trade
        result = agent.execute_trade(
            from_token=agent.tokens['USDC'].address,
            to_token=agent.tokens['WETH'].address,
            amount=10,  # Small amount for testing
            reason="Test trade from agent validation"
        )
        
        if "error" not in result:
            logger.info("✅ Sandbox trade test successful")
            logger.info(f"Trade result: {result}")
            return True
        else:
            logger.error(f"❌ Sandbox trade failed: {result}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Sandbox trade test failed: {e}")
        return False

def run_full_test():
    """Run all tests"""
    logger.info("Starting comprehensive agent tests...")
    
    tests = [
        ("API Connection", test_api_connection),
        ("Price Data", test_price_data),
        ("Trading Strategies", test_trading_strategies),
        ("Sandbox Trade", test_sandbox_trade),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        logger.info(f"\n{'='*50}")
        logger.info(f"Running: {test_name}")
        logger.info(f"{'='*50}")
        
        try:
            results[test_name] = test_func()
        except Exception as e:
            logger.error(f"Test {test_name} crashed: {e}")
            results[test_name] = False
    
    # Summary
    logger.info(f"\n{'='*50}")
    logger.info("TEST SUMMARY")
    logger.info(f"{'='*50}")
    
    passed = 0
    total = len(tests)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        logger.info(f"{test_name}: {status}")
        if result:
            passed += 1
    
    logger.info(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("🎉 All tests passed! Agent is ready for trading.")
    else:
        logger.warning(f"⚠️ {total - passed} tests failed. Please check the issues above.")
    
    return passed == total

if __name__ == "__main__":
    if len(sys.argv) > 1:
        test_name = sys.argv[1].lower()
        
        if test_name == "connection":
            test_api_connection()
        elif test_name == "price":
            test_price_data()
        elif test_name == "strategies":
            test_trading_strategies()
        elif test_name == "trade":
            test_sandbox_trade()
        else:
            logger.error(f"Unknown test: {test_name}")
            logger.info("Available tests: connection, price, strategies, trade")
    else:
        run_full_test()

