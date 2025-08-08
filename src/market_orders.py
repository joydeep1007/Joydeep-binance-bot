#!/usr/bin/env python3
"""
Market Orders Module for Binance Futures Trading Bot

This module handles market order placement on Binance Testnet.
Usage: python src/market_orders.py BTCUSDT BUY 0.01
"""

import argparse
import sys
from binance.exceptions import BinanceAPIException, BinanceOrderException
from utils import init_client, init_logger, validate_order_input, log_order_success, log_api_error, log_validation_error


def place_market_order(symbol, side, quantity):
    """
    Place a market order on Binance Testnet.
    
    Args:
        symbol (str): Trading symbol (e.g., 'BTCUSDT')
        side (str): Order side ('BUY' or 'SELL')
        quantity (float): Order quantity
    
    Returns:
        dict: Order response from Binance API or None if failed
    """
    logger = init_logger()
    
    try:
        # Validate input parameters
        is_valid, error_msg = validate_order_input(symbol, side, quantity)
        if not is_valid:
            log_validation_error("market order placement", error_msg, 
                               {"symbol": symbol, "side": side, "quantity": quantity})
            return None
        
        # Initialize Binance client (connected to testnet)
        client = init_client()
        
        logger.info(f"Attempting to place market order: {symbol} {side} {quantity}")
        
        # Place market order
        order = client.futures_create_order(
            symbol=symbol,
            side=side,
            type='MARKET',
            quantity=quantity
        )
        
        # Log successful order placement using enhanced logging
        log_order_success("Market", order)
        
        return order
        
    except ValueError as e:
        log_validation_error("market order placement", str(e), 
                           {"symbol": symbol, "side": side, "quantity": quantity})
        return None
        
    except BinanceAPIException as e:
        log_api_error(e, "market order placement")
        return None
        
    except BinanceOrderException as e:
        log_api_error(e, "market order placement")
        return None
        
    except Exception as e:
        log_api_error(e, "market order placement")
        return None
        
    except BinanceOrderException as e:
        logger.error(f"Binance Order Error: {e.message} (Code: {e.code})")
        return None
        
    except Exception as e:
        logger.error(f"Unexpected Error: {str(e)}")
        return None


def main():
    """
    Main function to handle CLI execution.
    """
    parser = argparse.ArgumentParser(
        description="Place market orders on Binance Testnet",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python src/market_orders.py BTCUSDT BUY 0.01
  python src/market_orders.py ETHUSDT SELL 0.1
        """
    )
    
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    parser.add_argument('quantity', type=float, help='Order quantity')
    
    args = parser.parse_args()
    
    # Place the market order
    result = place_market_order(args.symbol, args.side, args.quantity)
    
    if result:
        print(f"✅ Order placed successfully!")
        print(f"Order ID: {result.get('orderId', 'N/A')}")
        print(f"Status: {result.get('status', 'N/A')}")
    else:
        print("❌ Failed to place order. Check bot.log for details.")
        sys.exit(1)


if __name__ == "__main__":
    main()