# 🚀 Binance Futures Trading Bot

A comprehensive Python trading bot for Binance Futures with support for Market Orders, Limit Orders, and OCO (One-Cancels-Other) strategies. Built with robust validation, enhanced logging, and CLI interface for seamless trading automation.

## 📋 Table of Contents

- [Features](#-features)
- [Project Structure](#-project-structure)
- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [Logging](#-logging)
- [Examples](#-examples)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)
- [License](#-license)

## ✨ Features

### 🎯 Order Types

- **Market Orders**: Execute immediate buy/sell orders at current market price
- **Limit Orders**: Place orders at specific price levels with Good-Till-Cancelled (GTC) time in force
- **Stop-Limit Orders**: Conditional orders that trigger at a stop price and execute as limit orders
- **OCO Orders**: Advanced One-Cancels-Other orders combining take-profit and stop-loss strategies
- **TWAP Strategy**: Time-Weighted Average Price execution for large orders with reduced market impact

### 🔧 Core Capabilities

- **Binance Testnet Integration**: Safe testing environment for strategy development
- **Real-time Symbol Validation**: Validates trading pairs against live Binance exchange info
- **Comprehensive Input Validation**: Ensures all parameters meet exchange requirements
- **Enhanced Logging**: Detailed logging with timestamps, error traces, and operation context
- **CLI Interface**: Easy-to-use command-line interface for all order types
- **Error Handling**: Robust exception handling with detailed error messages

## 📁 Project Structure

```
binance-trading-bot/
├── src/
│   ├── utils.py              # Core utilities, validation, and logging
│   ├── market_orders.py      # Market order implementation
│   ├── limit_orders.py       # Limit order implementation
│   └── advanced/
│       ├── oco.py           # OCO order implementation
│       ├── stop_limit.py    # Stop-limit order implementation
│       └── twap.py          # TWAP strategy implementation
├── .env                     # Environment variables (create from .env.example)
├── .env.example            # Environment variables template
├── requirements.txt        # Python dependencies
├── bot.log                # Trading bot logs
└── README.md              # This file
```

## 🛠 Prerequisites

- **Python 3.8+**
- **Binance Account** with Futures enabled
- **Binance Testnet Account** (recommended for testing)

## 📦 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/binance-trading-bot.git
cd binance-trading-bot
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## ⚙️ Configuration

### 1. Create Environment File

Copy the example environment file and add your API credentials:

```bash
cp .env.example .env
```

### 2. Configure API Credentials

Edit `.env` file and add your Binance Testnet API credentials:

```env
# Binance Testnet API Credentials
# Get your testnet API key and secret from https://testnet.binancefuture.com/
BINANCE_TESTNET_API_KEY=your_testnet_api_key_here
BINANCE_TESTNET_API_SECRET=your_testnet_api_secret_here
```

### 3. Obtain Testnet Credentials

1. Visit [Binance Testnet](https://testnet.binancefuture.com/)
2. Create an account or log in
3. Go to API Management
4. Create a new API key
5. Enable Futures Trading permissions
6. Copy the API Key and Secret to your `.env` file

> ⚠️ **Security Note**: Never commit your `.env` file to version control. The `.env` file contains sensitive API credentials.

## 🚀 Usage

### Market Orders

Execute immediate buy/sell orders at current market price.

```bash
python src/market_orders.py <SYMBOL> <SIDE> <QUANTITY>
```

**Parameters:**
- `SYMBOL`: Trading pair (e.g., BTCUSDT, ETHUSDT)
- `SIDE`: Order direction (BUY or SELL)
- `QUANTITY`: Order amount

**Example:**
```bash
python src/market_orders.py BTCUSDT BUY 0.001
```

### Limit Orders

Place orders at specific price levels.

```bash
python src/limit_orders.py <SYMBOL> <SIDE> <QUANTITY> <PRICE>
```

**Parameters:**
- `SYMBOL`: Trading pair (e.g., BTCUSDT, ETHUSDT)
- `SIDE`: Order direction (BUY or SELL)
- `QUANTITY`: Order amount
- `PRICE`: Target execution price

**Example:**
```bash
python src/limit_orders.py BTCUSDT BUY 0.001 58000
```

### Stop-Limit Orders

Conditional orders that trigger when a stop price is reached and then execute as limit orders.

```bash
python src/advanced/stop_limit.py <SYMBOL> <SIDE> <QUANTITY> <STOP_PRICE> <LIMIT_PRICE>
```

**Parameters:**
- `SYMBOL`: Trading pair (e.g., BTCUSDT, ETHUSDT)
- `SIDE`: Order direction (BUY or SELL)
- `QUANTITY`: Order amount
- `STOP_PRICE`: Price that triggers the order
- `LIMIT_PRICE`: Execution price once triggered

**Stop-Limit Logic:**
- **BUY Stop-Limit**: Triggers when price rises to stop_price, then places limit buy at limit_price (breakout entries)
- **SELL Stop-Limit**: Triggers when price falls to stop_price, then places limit sell at limit_price (stop-loss protection)

**Price Relationships:**
- **BUY**: limit_price ≥ stop_price (recommended for better fill probability)
- **SELL**: limit_price ≤ stop_price (recommended for better fill probability)

**Examples:**
```bash
# BUY stop-limit (breakout entry)
python src/advanced/stop_limit.py BTCUSDT BUY 0.001 120000 120500

# SELL stop-limit (stop-loss protection)
python src/advanced/stop_limit.py BTCUSDT SELL 0.001 110000 109500
```

### OCO Orders

Advanced One-Cancels-Other orders with take-profit and stop-loss.

```bash
python src/advanced/oco.py <SYMBOL> <SIDE> <QUANTITY> <TAKE_PROFIT> <STOP_PRICE> <STOP_LIMIT>
```

**Parameters:**
- `SYMBOL`: Trading pair (e.g., BTCUSDT, ETHUSDT)
- `SIDE`: Initial position direction (BUY or SELL)
- `QUANTITY`: Order amount
- `TAKE_PROFIT`: Take-profit price
- `STOP_PRICE`: Stop-loss trigger price
- `STOP_LIMIT`: Stop-loss execution price

**Example:**
```bash
python src/advanced/oco.py BTCUSDT BUY 0.001 59000 58000 57500
```

### TWAP Strategy

Time-Weighted Average Price strategy for executing large orders with reduced market impact.

```bash
python src/advanced/twap.py <SYMBOL> <SIDE> <TOTAL_QUANTITY> <CHUNKS> <INTERVAL_SECONDS>
```

**Parameters:**
- `SYMBOL`: Trading pair (e.g., BTCUSDT, ETHUSDT)
- `SIDE`: Order direction (BUY or SELL)
- `TOTAL_QUANTITY`: Total amount to execute
- `CHUNKS`: Number of smaller orders to split into
- `INTERVAL_SECONDS`: Time delay between each chunk execution

**Example:**
```bash
python src/advanced/twap.py BTCUSDT BUY 0.1 5 10
```

This will:
- Split 0.1 BTC into 5 chunks of 0.02 BTC each
- Execute one chunk every 10 seconds
- Complete the strategy in 40 seconds (4 intervals)

### Help Commands

Get detailed help for any order type:

```bash
python src/market_orders.py --help
python src/limit_orders.py --help
python src/advanced/stop_limit.py --help
python src/advanced/oco.py --help
python src/advanced/twap.py --help
```

## 📊 Logging

### Log File Location

All trading activities are logged to:
```
bot.log
```

### Log Format

Logs use a standardized format for easy parsing:
```
2025-08-08 14:36:02 - INFO - Market order placed: {symbol: BTCUSDT, side: BUY, quantity: 0.001, orderId: 5552673568, status: NEW}
```

### Log Categories

- **INFO**: Successful operations, order placements, system status
- **WARNING**: Non-critical issues, connectivity warnings
- **ERROR**: Validation errors, API errors, failed operations

### What Gets Logged

- ✅ **Successful Order Placement**: Complete order details
- ❌ **API Errors**: Error codes, messages, and full stack traces
- ⚠️ **Input Validation Errors**: Invalid parameters with context
- 🔄 **System Operations**: Connection status, validation results

## 💡 Examples

### Complete Trading Session

```bash
# 1. Place a market buy order
python src/market_orders.py BTCUSDT BUY 0.001

# 2. Set a limit sell order for profit
python src/limit_orders.py BTCUSDT SELL 0.001 60000

# 3. Set stop-limit for risk management
python src/advanced/stop_limit.py BTCUSDT SELL 0.001 58000 57500

# 4. Create OCO order for comprehensive strategy
python src/advanced/oco.py BTCUSDT BUY 0.001 59000 58000 57500

# 5. Execute large order with TWAP strategy
python src/advanced/twap.py BTCUSDT BUY 0.01 5 30
```

### TWAP Strategy Example

Execute a large order with reduced market impact:

```bash
# Split 0.05 BTC purchase into 10 chunks over 5 minutes
python src/advanced/twap.py BTCUSDT BUY 0.05 10 30

# Expected execution:
# - 10 orders of 0.005 BTC each
# - One order every 30 seconds
# - Total execution time: 4.5 minutes
# - Reduced market impact compared to single large order
```

### Expected Output

```bash
✅ Order placed successfully!
Order ID: 5552673568
Status: NEW
```

### Log Output

```log
2025-08-08 14:36:02 - INFO - Attempting to place market order: BTCUSDT BUY 0.001
2025-08-08 14:36:02 - INFO - Market order placed: {symbol: BTCUSDT, side: BUY, quantity: 0.001, orderId: 5552673568, status: NEW}
```

## 🔧 Troubleshooting

### Common Issues

#### 1. **Invalid API Key Error**
```
Binance API Error: Invalid API-key, IP, or permissions for action (Code: -2015)
```
**Solution:**
- Verify API credentials in `.env` file
- Ensure you're using Testnet credentials for testnet environment
- Check API key permissions include Futures Trading

#### 2. **Symbol Not Found Error**
```
Validation error: Symbol 'INVALIDPAIR' is not a valid Binance Futures trading pair
```
**Solution:**
- Use valid Binance Futures trading pairs (e.g., BTCUSDT, ETHUSDT)
- Check symbol format (no spaces, correct spelling)

#### 3. **Minimum Notional Error**
```
Binance API Error: Order's notional must be no smaller than 100 (Code: -4164)
```
**Solution:**
- Increase order quantity to meet minimum value requirement
- For BTCUSDT: quantity × price should be ≥ 100 USDT

#### 4. **Precision Error**
```
Binance API Error: Precision is over the maximum defined for this asset (Code: -1111)
```
**Solution:**
- Use appropriate decimal places for the trading pair
- Check Binance documentation for symbol precision requirements

### Debug Tips

1. **Check Logs**: Always review `bot.log` for detailed error information
2. **Validate Inputs**: Ensure all parameters meet exchange requirements
3. **Test with Small Amounts**: Start with minimal quantities for testing
4. **Use Testnet**: Always test strategies on Testnet before live trading


