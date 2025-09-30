"""
Recall Trading Agent
Crypto trading agent for Recall network competitions
"""

import os
import json
import time
import logging
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from dotenv import load_dotenv
import pandas as pd
import numpy as np

# Import our custom trading strategies
from trading_strategies import (
    MomentumStrategy, 
    MeanReversionStrategy, 
    MACDStrategy, 
    StrategyCombiner, 
    RiskManager
)

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('trading_agent.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class TradingConfig:
    """Trading configuration parameters"""
    api_key: str
    base_url: str = "https://api.sandbox.competitions.recall.network"  # Sandbox for testing
    # base_url: str = "https://api.competitions.recall.network"  # Production
    default_amount: float = 100.0
    max_position_size: float = 1000.0
    risk_threshold: float = 0.02  # 2% risk per trade
    stop_loss_percentage: float = 0.05  # 5% stop loss
    take_profit_percentage: float = 0.10  # 10% take profit
    max_trades_per_hour: int = 10

@dataclass
class TokenInfo:
    """Token information structure"""
    address: str
    symbol: str
    decimals: int
    name: str

class RecallTradingAgent:
    """Main trading agent class for Recall competitions"""
    
    def __init__(self, config: TradingConfig):
        self.config = config
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {config.api_key}",
            "Content-Type": "application/json"
        })
        
        # Common token addresses (mainnet)
        self.tokens = {
            'USDC': TokenInfo(
                address="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
                symbol="USDC",
                decimals=6,
                name="USD Coin"
            ),
            'WETH': TokenInfo(
                address="0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",
                symbol="WETH",
                decimals=18,
                name="Wrapped Ether"
            ),
            'USDT': TokenInfo(
                address="0xdAC17F958D2ee523a2206206994597C13D831ec7",
                symbol="USDT",
                decimals=6,
                name="Tether USD"
            ),
            'WBTC': TokenInfo(
                address="0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599",
                symbol="WBTC",
                decimals=8,
                name="Wrapped Bitcoin"
            ),
            'DAI': TokenInfo(
                address="0x6B175474E89094C44Da98b954EedeAC495271d0F",
                symbol="DAI",
                decimals=18,
                name="Dai Stablecoin"
            )
        }
        
        # Trading state
        self.positions = {}
        self.trade_history = []
        self.last_trade_time = None
        self.hourly_trade_count = 0
        self.current_hour = datetime.now().hour
        
        # Price history for technical analysis
        self.price_history = {}
        
        # Initialize trading strategies
        self.momentum_strategy = MomentumStrategy()
        self.mean_reversion_strategy = MeanReversionStrategy()
        self.macd_strategy = MACDStrategy()
        
        # Combine strategies with weights
        self.strategy_combiner = StrategyCombiner(
            strategies=[self.momentum_strategy, self.mean_reversion_strategy, self.macd_strategy],
            weights=[0.4, 0.3, 0.3]  # 40% momentum, 30% mean reversion, 30% MACD
        )
        
        # Risk management
        self.risk_manager = RiskManager(
            max_risk_per_trade=config.risk_threshold,
            max_portfolio_risk=0.1
        )
        
        logger.info("Trading agent initialized successfully")

    def _make_request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Dict:
        """Make API request to Recall network with enhanced error handling"""
        url = f"{self.config.base_url}{endpoint}"
        
        try:
            if method.upper() == "GET":
                response = self.session.get(url, timeout=30)
            elif method.upper() == "POST":
                response = self.session.post(url, json=data, timeout=30)
            elif method.upper() == "PUT":
                response = self.session.put(url, json=data, timeout=30)
            elif method.upper() == "DELETE":
                response = self.session.delete(url, timeout=30)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            # Enhanced error handling
            if response.status_code == 401:
                logger.error("Authentication failed - check API key")
                raise Exception("Invalid API key or authentication failed")
            elif response.status_code == 403:
                logger.error("Access forbidden - insufficient permissions")
                raise Exception("API access forbidden - check permissions")
            elif response.status_code == 429:
                logger.error("Rate limit exceeded")
                raise Exception("Rate limit exceeded - please wait before retrying")
            elif response.status_code == 500:
                logger.error("Internal server error from Recall API")
                raise Exception("Recall API server error - please try again later")
            
            response.raise_for_status()
            
            # Try to parse JSON response
            try:
                return response.json()
            except json.JSONDecodeError:
                logger.error(f"Invalid JSON response: {response.text}")
                return {"error": "Invalid JSON response from API"}
            
        except requests.exceptions.Timeout:
            logger.error(f"API request timeout for {endpoint}")
            raise Exception("API request timeout - network may be slow")
        except requests.exceptions.ConnectionError:
            logger.error(f"Connection error for {endpoint}")
            raise Exception("Cannot connect to Recall API - check network connection")
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {e}")
            if hasattr(e, 'response') and e.response is not None:
                logger.error(f"Response status: {e.response.status_code}")
                logger.error(f"Response text: {e.response.text}")
            raise

    def get_portfolio(self) -> Dict:
        """Get current portfolio information from Recall API"""
        try:
            portfolio = self._make_request("GET", "/api/agent/portfolio")
            
            # Validate portfolio data structure
            if not isinstance(portfolio, dict):
                logger.error("Invalid portfolio data format")
                return {"error": "Invalid portfolio data format"}
            
            # Check for required fields
            required_fields = ["total_value", "balances"]
            missing_fields = [field for field in required_fields if field not in portfolio]
            
            if missing_fields:
                logger.warning(f"Portfolio missing fields: {missing_fields}")
            
            logger.info(f"Portfolio retrieved successfully - Total value: {portfolio.get('total_value', 'Unknown')}")
            return portfolio
            
        except Exception as e:
            logger.error(f"Failed to get portfolio from Recall API: {e}")
            return {"error": str(e), "total_value": 0, "balances": {}}

    def get_price_data(self, from_token: str, to_token: str) -> Dict:
        """Get current price data for token pair from Recall API"""
        try:
            endpoint = f"/api/price/{from_token}/{to_token}"
            price_data = self._make_request("GET", endpoint)
            
            # Validate price data
            if not isinstance(price_data, dict):
                logger.error(f"Invalid price data format for {from_token}/{to_token}")
                return {"error": "Invalid price data format"}
            
            # Check for price field
            if "price" not in price_data:
                logger.error(f"Price data missing 'price' field for {from_token}/{to_token}")
                return {"error": "Price field missing"}
            
            price = price_data.get("price", 0)
            if price <= 0:
                logger.error(f"Invalid price value: {price} for {from_token}/{to_token}")
                return {"error": "Invalid price value"}
            
            logger.info(f"Price data retrieved - {from_token}/{to_token}: {price}")
            return price_data
            
        except Exception as e:
            logger.error(f"Failed to get price data from Recall API for {from_token}/{to_token}: {e}")
            return {"error": str(e), "price": 0}

    def execute_trade(self, from_token: str, to_token: str, amount: float, reason: str = "") -> Dict:
        """Execute a trade on Recall network with enhanced validation"""
        current_time = datetime.now()
        
        # Check rate limiting
        if self._is_rate_limited(current_time):
            logger.warning("Rate limit reached, skipping trade")
            return {"error": "Rate limit exceeded", "skipped": True}
        
        # Validate trade parameters
        validation_result = self._validate_trade(from_token, to_token, amount)
        if not validation_result["valid"]:
            logger.error(f"Trade validation failed: {validation_result['reason']}")
            return {"error": validation_result["reason"], "validation_failed": True}
        
        # Check portfolio balance before trade
        portfolio = self.get_portfolio()
        if "error" in portfolio:
            logger.error("Cannot check portfolio balance for trade")
            return {"error": "Cannot verify portfolio balance", "portfolio_error": True}
        
        # Prepare trade payload
        payload = {
            "fromToken": from_token,
            "toToken": to_token,
            "amount": str(amount),
            "reason": reason or f"Automated trade at {current_time}",
            "timestamp": current_time.isoformat()
        }
        
        try:
            logger.info(f"Executing trade via Recall API: {amount} {from_token} -> {to_token}")
            logger.info(f"Trade reason: {payload['reason']}")
            
            result = self._make_request("POST", "/api/trade/execute", payload)
            
            # Validate trade result
            if "error" in result:
                logger.error(f"Trade execution failed: {result['error']}")
                return result
            
            # Check for required fields in successful trade result
            required_trade_fields = ["transaction_id", "status", "executed_amount"]
            missing_fields = [field for field in required_trade_fields if field not in result]
            
            if missing_fields:
                logger.warning(f"Trade result missing fields: {missing_fields}")
            
            # Update trade tracking
            self._update_trade_tracking(current_time)
            self.trade_history.append({
                "timestamp": current_time,
                "from_token": from_token,
                "to_token": to_token,
                "amount": amount,
                "reason": reason,
                "result": result,
                "success": True
            })
            
            logger.info(f"Trade executed successfully via Recall API: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Trade execution failed via Recall API: {e}")
            
            # Record failed trade
            self.trade_history.append({
                "timestamp": current_time,
                "from_token": from_token,
                "to_token": to_token,
                "amount": amount,
                "reason": reason,
                "error": str(e),
                "success": False
            })
            
            return {"error": str(e), "api_error": True}

    def _is_rate_limited(self, current_time: datetime) -> bool:
        """Check if we're hitting rate limits"""
        current_hour = current_time.hour
        
        # Reset counter if hour changed
        if current_hour != self.current_hour:
            self.hourly_trade_count = 0
            self.current_hour = current_hour
        
        return self.hourly_trade_count >= self.config.max_trades_per_hour

    def _validate_trade(self, from_token: str, to_token: str, amount: float) -> Dict:
        """Validate trade parameters with detailed error messages"""
        if amount <= 0:
            return {"valid": False, "reason": "Trade amount must be positive"}
        
        if amount > self.config.max_position_size:
            return {"valid": False, "reason": f"Trade amount ({amount}) exceeds maximum position size ({self.config.max_position_size})"}
        
        if from_token == to_token:
            return {"valid": False, "reason": "Cannot trade token to itself"}
        
        # Validate token addresses
        if not from_token or not to_token:
            return {"valid": False, "reason": "Token addresses cannot be empty"}
        
        if len(from_token) != 42 or len(to_token) != 42:
            return {"valid": False, "reason": "Invalid token address format"}
        
        # Check if tokens are in our known token list
        known_tokens = [token.address for token in self.tokens.values()]
        if from_token not in known_tokens or to_token not in known_tokens:
            logger.warning(f"Trading with potentially unknown tokens: {from_token}, {to_token}")
        
        return {"valid": True, "reason": "Trade parameters are valid"}

    def _update_trade_tracking(self, current_time: datetime):
        """Update trade tracking variables"""
        self.last_trade_time = current_time
        self.hourly_trade_count += 1

    def _get_token_symbol(self, token_address: str) -> str:
        """Get token symbol from address"""
        for symbol, token_info in self.tokens.items():
            if token_info.address.lower() == token_address.lower():
                return symbol
        return token_address[:8] + "..."  # Return truncated address if not found

    def calculate_technical_indicators(self, price_history: List[float]) -> Dict:
        """Calculate technical indicators for trading decisions"""
        if len(price_history) < 20:
            return {}
        
        prices = np.array(price_history)
        
        # Simple Moving Averages
        sma_5 = np.mean(prices[-5:])
        sma_20 = np.mean(prices[-20:])
        
        # RSI calculation
        delta = np.diff(prices)
        gain = np.where(delta > 0, delta, 0)
        loss = np.where(delta < 0, -delta, 0)
        
        if len(gain) >= 14:
            avg_gain = np.mean(gain[-14:])
            avg_loss = np.mean(loss[-14:])
            
            if avg_loss != 0:
                rs = avg_gain / avg_loss
                rsi = 100 - (100 / (1 + rs))
            else:
                rsi = 100
        else:
            rsi = 50  # Neutral RSI
        
        # Bollinger Bands
        if len(prices) >= 20:
            sma_20 = np.mean(prices[-20:])
            std_20 = np.std(prices[-20:])
            upper_band = sma_20 + (2 * std_20)
            lower_band = sma_20 - (2 * std_20)
        else:
            upper_band = lower_band = sma_20 = 0
        
        return {
            "sma_5": sma_5,
            "sma_20": sma_20,
            "rsi": rsi,
            "bollinger_upper": upper_band,
            "bollinger_lower": lower_band,
            "current_price": prices[-1]
        }

    def update_price_history(self, token_pair: Tuple[str, str], price: float):
        """Update price history for technical analysis"""
        pair_key = f"{token_pair[0]}_{token_pair[1]}"
        
        if pair_key not in self.price_history:
            self.price_history[pair_key] = []
        
        self.price_history[pair_key].append(price)
        
        # Keep only last 100 prices to manage memory
        if len(self.price_history[pair_key]) > 100:
            self.price_history[pair_key] = self.price_history[pair_key][-100:]

    def analyze_market_conditions(self, token_pair: Tuple[str, str]) -> Dict:
        """Analyze market conditions using advanced technical analysis"""
        from_token, to_token = token_pair
        
        # Get current price
        price_data = self.get_price_data(from_token, to_token)
        if not price_data:
            return {"signal": "hold", "confidence": 0, "reason": "No price data"}
        
        current_price = price_data.get("price", 0)
        if current_price == 0:
            return {"signal": "hold", "confidence": 0, "reason": "Invalid price"}
        
        # Update price history
        self.update_price_history(token_pair, current_price)
        
        # Get price history for analysis
        pair_key = f"{from_token}_{to_token}"
        prices = self.price_history.get(pair_key, [])
        
        # Need at least 20 data points for reliable analysis
        if len(prices) < 20:
            return {
                "signal": "hold", 
                "confidence": 0, 
                "reason": f"Insufficient data ({len(prices)}/20 points)"
            }
        
        # Use combined strategy analysis
        try:
            analysis = self.strategy_combiner.analyze(prices)
            
            # Add current price and timestamp
            analysis["current_price"] = current_price
            analysis["analysis_time"] = datetime.now()
            analysis["data_points"] = len(prices)
            
            logger.info(f"Market analysis for {pair_key}: {analysis}")
            return analysis
            
        except Exception as e:
            logger.error(f"Strategy analysis failed: {e}")
            return {
                "signal": "hold",
                "confidence": 0,
                "reason": f"Analysis error: {str(e)}",
                "current_price": current_price,
                "analysis_time": datetime.now()
            }

    def run_trading_strategy(self):
        """Main trading strategy execution using only Recall API data"""
        logger.info("Starting trading strategy execution - Using Recall API data only")
        
        # Get current portfolio from Recall API
        portfolio = self.get_portfolio()
        if "error" in portfolio:
            logger.error("Cannot proceed without portfolio data from Recall API")
            return
        
        portfolio_value = portfolio.get("total_value", 0)
        if portfolio_value <= 0:
            logger.error(f"Invalid portfolio value from Recall API: {portfolio_value}")
            return
            
        logger.info(f"Current portfolio value from Recall API: {portfolio_value}")
        
        # Get available balances from Recall API
        balances = portfolio.get("balances", {})
        logger.info(f"Available balances from Recall API: {balances}")
        
        # Define trading pairs to monitor (only using Recall API data)
        trading_pairs = [
            (self.tokens['USDC'].address, self.tokens['WETH'].address, 'USDC-WETH'),
            (self.tokens['USDC'].address, self.tokens['WBTC'].address, 'USDC-WBTC'),
            (self.tokens['USDC'].address, self.tokens['DAI'].address, 'USDC-DAI'),
        ]
        
        for from_token, to_token, pair_name in trading_pairs:
            try:
                # Analyze market conditions
                analysis = self.analyze_market_conditions((from_token, to_token))
                
                if analysis["signal"] == "buy" and analysis["confidence"] > 0.3:
                    # Check if we have sufficient balance from Recall API
                    from_token_symbol = self._get_token_symbol(from_token)
                    available_balance = balances.get(from_token, 0)
                    
                    if available_balance <= 0:
                        logger.warning(f"Insufficient {from_token_symbol} balance from Recall API: {available_balance}")
                        continue
                    
                    # Calculate position size using risk management and available balance
                    stop_loss_distance = self.config.stop_loss_percentage
                    max_position_by_balance = min(available_balance * 0.95, self.config.max_position_size)  # Use 95% of available balance
                    
                    position_size = self.risk_manager.calculate_position_size(
                        portfolio_value=portfolio_value,
                        trade_confidence=analysis["confidence"],
                        stop_loss_distance=stop_loss_distance
                    )
                    
                    # Ensure we don't exceed available balance
                    position_size = min(position_size, max_position_by_balance)
                    
                    if position_size > 0:
                        logger.info(f"Executing buy trade via Recall API: {position_size} {from_token_symbol}")
                        result = self.execute_trade(
                            from_token=from_token,
                            to_token=to_token,
                            amount=position_size,
                            reason=f"Buy signal from Recall API: {analysis['reason']} (confidence: {analysis['confidence']:.2f})"
                        )
                        
                        logger.info(f"Buy trade result from Recall API for {pair_name}: {result}")
                        
                        # Record position for risk management (only if trade successful)
                        if "error" not in result and result.get("success", True):
                            self.positions[f"{from_token}_{to_token}"] = {
                                "entry_price": analysis["current_price"],
                                "amount": position_size,
                                "timestamp": datetime.now(),
                                "stop_loss": analysis["current_price"] * (1 - self.config.stop_loss_percentage),
                                "take_profit": analysis["current_price"] * (1 + self.config.take_profit_percentage),
                                "transaction_id": result.get("transaction_id", "unknown")
                            }
                    else:
                        logger.info(f"Position size too small for {pair_name}: {position_size}")
                    
                elif analysis["signal"] == "sell" and analysis["confidence"] > 0.3:
                    # Check if we have a position to close
                    position_key = f"{to_token}_{from_token}"  # Reverse for sell
                    
                    if position_key in self.positions:
                        position = self.positions[position_key]
                        
                        # Check stop loss and take profit using Recall API data
                        should_close = (
                            self.risk_manager.should_stop_loss(
                                position["entry_price"], 
                                analysis["current_price"], 
                                self.config.stop_loss_percentage
                            ) or
                            self.risk_manager.should_take_profit(
                                position["entry_price"], 
                                analysis["current_price"], 
                                self.config.take_profit_percentage
                            )
                        )
                        
                        if should_close or analysis["confidence"] > 0.6:
                            # Verify we have sufficient balance to sell
                            to_token_symbol = self._get_token_symbol(to_token)
                            available_to_sell = balances.get(to_token, 0)
                            
                            if available_to_sell <= 0:
                                logger.warning(f"Cannot sell {to_token_symbol} - insufficient balance from Recall API: {available_to_sell}")
                                # Remove position from tracking since we can't sell
                                del self.positions[position_key]
                                continue
                            
                            # Execute sell trade via Recall API
                            sell_amount = min(position["amount"], available_to_sell)
                            logger.info(f"Executing sell trade via Recall API: {sell_amount} {to_token_symbol}")
                            
                            result = self.execute_trade(
                                from_token=to_token,
                                to_token=from_token,
                                amount=sell_amount,
                                reason=f"Sell signal from Recall API: {analysis['reason']} (confidence: {analysis['confidence']:.2f})"
                            )
                            
                            logger.info(f"Sell trade result from Recall API for {pair_name}: {result}")
                            
                            # Remove position only if trade successful
                            if "error" not in result and result.get("success", True):
                                del self.positions[position_key]
                                logger.info(f"Position closed successfully for {pair_name}")
                    else:
                        # No position to close, but strong sell signal
                        logger.info(f"Strong sell signal from Recall API for {pair_name} but no position to close")
                
                # Add delay between trades to avoid rate limiting
                time.sleep(2)
                
            except Exception as e:
                logger.error(f"Error in trading strategy for pair {pair_name}: {e}")
                continue
        
        # Log current positions
        if self.positions:
            logger.info(f"Current open positions: {len(self.positions)}")
            for pos_key, pos_data in self.positions.items():
                logger.info(f"Position {pos_key}: {pos_data}")
        else:
            logger.info("No open positions")

    def run_continuous(self, interval_minutes: int = 5):
        """Run trading agent continuously"""
        logger.info(f"Starting continuous trading with {interval_minutes} minute intervals")
        
        while True:
            try:
                self.run_trading_strategy()
                logger.info(f"Sleeping for {interval_minutes} minutes...")
                time.sleep(interval_minutes * 60)
                
            except KeyboardInterrupt:
                logger.info("Trading agent stopped by user")
                break
            except Exception as e:
                logger.error(f"Error in continuous trading: {e}")
                time.sleep(60)  # Wait 1 minute before retrying

def main():
    """Main function to run the trading agent"""
    # Load configuration
    api_key = os.getenv("RECALL_API_KEY")
    if not api_key:
        logger.error("RECALL_API_KEY not found in environment variables")
        logger.info("Please create a .env file with your API key")
        return
    
    config = TradingConfig(
        api_key=api_key,
        default_amount=float(os.getenv("DEFAULT_AMOUNT", "100")),
        max_position_size=float(os.getenv("MAX_POSITION_SIZE", "1000")),
        risk_threshold=float(os.getenv("RISK_THRESHOLD", "0.02")),
        stop_loss_percentage=float(os.getenv("STOP_LOSS_PERCENTAGE", "0.05")),
        take_profit_percentage=float(os.getenv("TAKE_PROFIT_PERCENTAGE", "0.10")),
        max_trades_per_hour=int(os.getenv("MAX_TRADES_PER_HOUR", "10"))
    )
    
    # Create and run agent
    agent = RecallTradingAgent(config)
    
    # Test connection first with Recall API
    try:
        logger.info("Testing connection to Recall API...")
        portfolio = agent.get_portfolio()
        
        if "error" in portfolio:
            logger.error(f"Recall API connection test failed: {portfolio['error']}")
            logger.error("Please check your API key and network connection")
            return
        
        logger.info("Recall API connection test successful")
        logger.info(f"Portfolio value: {portfolio.get('total_value', 'Unknown')}")
        
    except Exception as e:
        logger.error(f"Recall API connection test failed: {e}")
        logger.error("Please verify your RECALL_API_KEY and network connection")
        return
    
    # Run single strategy execution or continuous mode
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--continuous":
        agent.run_continuous()
    else:
        agent.run_trading_strategy()

if __name__ == "__main__":
    main()
