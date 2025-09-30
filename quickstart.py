"""
Quickstart script for Recall Trading Agent
Bu script agent'ı hızlıca kurmak ve test etmek için kullanılır.
"""

import os
import sys
import subprocess
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        logger.error("Python 3.8+ is required. Current version: {}.{}".format(version.major, version.minor))
        return False
    
    logger.info(f"✅ Python version: {version.major}.{version.minor}.{version.micro}")
    return True

def install_requirements():
    """Install required packages"""
    logger.info("Installing required packages...")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        logger.info("✅ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ Failed to install requirements: {e}")
        return False

def setup_env_file():
    """Setup environment file"""
    env_file = Path(".env")
    example_file = Path("env_example.txt")
    
    if env_file.exists():
        logger.info("✅ .env file already exists")
        return True
    
    if not example_file.exists():
        logger.error("❌ env_example.txt not found")
        return False
    
    # Copy example to .env
    try:
        with open(example_file, 'r') as src, open(env_file, 'w') as dst:
            dst.write(src.read())
        
        logger.info("✅ Created .env file from template")
        logger.warning("⚠️ Please edit .env file and add your RECALL_API_KEY")
        return True
    except Exception as e:
        logger.error(f"❌ Failed to create .env file: {e}")
        return False

def check_api_key():
    """Check if API key is configured"""
    env_file = Path(".env")
    
    if not env_file.exists():
        logger.error("❌ .env file not found")
        return False
    
    try:
        with open(env_file, 'r') as f:
            content = f.read()
            
        if "pk_live_your_key_here" in content or "RECALL_API_KEY=" not in content:
            logger.warning("⚠️ API key not configured in .env file")
            logger.info("Please edit .env file and add your RECALL_API_KEY")
            return False
        
        logger.info("✅ API key appears to be configured")
        return True
    except Exception as e:
        logger.error(f"❌ Failed to read .env file: {e}")
        return False

def run_tests():
    """Run basic tests"""
    logger.info("Running basic tests...")
    
    try:
        # Import test to check if everything is working
        from test_agent import test_trading_strategies
        
        if test_trading_strategies():
            logger.info("✅ Basic tests passed")
            return True
        else:
            logger.error("❌ Basic tests failed")
            return False
    except Exception as e:
        logger.error(f"❌ Failed to run tests: {e}")
        return False

def main():
    """Main quickstart function"""
    logger.info("🚀 Recall Trading Agent Quickstart")
    logger.info("=" * 50)
    
    steps = [
        ("Checking Python version", check_python_version),
        ("Installing requirements", install_requirements),
        ("Setting up environment file", setup_env_file),
        ("Checking API key configuration", check_api_key),
        ("Running basic tests", run_tests),
    ]
    
    for step_name, step_func in steps:
        logger.info(f"\n📋 {step_name}...")
        
        try:
            if not step_func():
                logger.error(f"❌ {step_name} failed")
                logger.info("\n💡 Please fix the issue above and run quickstart again")
                return False
        except Exception as e:
            logger.error(f"❌ {step_name} crashed: {e}")
            return False
    
    logger.info("\n" + "=" * 50)
    logger.info("🎉 Quickstart completed successfully!")
    logger.info("=" * 50)
    
    logger.info("\n📚 Next steps:")
    logger.info("1. Get your API key from: https://docs.recall.network/competitions/developer-guides/create-agent")
    logger.info("2. Edit .env file and add your RECALL_API_KEY")
    logger.info("3. Run tests: python test_agent.py")
    logger.info("4. Start trading: python recall_trading_agent.py")
    
    logger.info("\n🔗 Useful links:")
    logger.info("- Documentation: https://docs.recall.network/")
    logger.info("- API Reference: https://docs.recall.network/api-reference/endpoints")
    logger.info("- Competitions: https://docs.recall.network/competitions")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

