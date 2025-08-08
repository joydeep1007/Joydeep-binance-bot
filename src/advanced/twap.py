#!/usr/bin/env python3
"""
TWAP (Time-Weighted Average Price) Strategy for Binance Futures Trading Bot

This module implements a basic TWAP strategy that breaks large orders into smaller chunks
and executes them at fixed time intervals to reduce market impact.

Usage: python src/advanced/twap.py BTCUSDT BUY 0.1 5 10
Where:
- 0.1 = total quantity to execute
- 5 = number of chunks to split the order into
- 10 = interval between executions in seconds
"""

import argparse
import sys
import os
import time
from datetime import datetime, timedelta
# Add the parent directory to the path to import utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from binance.exceptions import BinanceAPIException, BinanceOrderException
from utils import (init_client, init_logger, validate_twap_input, 
                   log_order_success, log_api_error, log_validation_error)


def execute_twap_strategy(symbol, side, total_quantity, chunks, interval_seconds):
    """
    Execute TWAP strategy by breaking a large order into smaller chunks.
    
    Args:
        symbol (str): Trading symbol (e.g., 'BTCUSDT')
        side (str): Order side ('BUY' or 'SELL')
        total_quantity (float): Total quantity to execute
        chunks (int): Number of chunks to split the order into
        interval_seconds (int): Time interval between chunks in seconds
    
    Returns:
        list: List of executed orders or empty list if failed
    """
    logger = init_logger()
    executed_orders = []
    
    try:
        # Validate input parameters
        is_valid, error_msg = validate_twap_input(symbol, side, total_quantity, chunks, interval_seconds)
        if not is_valid:
            log_validation_error("TWAP strategy execution", error_msg, 
                               {"symbol": symbol, "side": side, "total_quantity": total_quantity, 
                                "chunks": chunks, "interval_seconds": interval_seconds})
            return []
        
        # Initialize Binance client (connected to testnet)
        client = init_client()
        
        # Calculate chunk size
        chunk_size = float(total_quantity) / chunks
        
        logger.info(f"Starting TWAP strategy execution for {symbol}")
        logger.info(f"Total quantity: {total_quantity}, Chunks: {chunks}, Chunk size: {chunk_size:.6f}")
        logger.info(f"Interval: {interval_seconds} seconds, Estimated total time: {(chunks-1) * interval_seconds} seconds")
        
        start_time = datetime.now()
        
        # Execute each chunk
        for chunk_num in range(1, chunks + 1):
            try:
                logger.info(f"Executing chunk {chunk_num}/{chunks}: {side} {chunk_size:.6f} {symbol}")
                
                # Place market order for this chunk
                order = client.futures_create_order(
                    symbol=symbol,
                    side=side,
                    type='MARKET',
                    quantity=f"{chunk_size:.6f}"
                )
                
                # Log successful chunk execution
                log_order_success(f"TWAP Chunk {chunk_num}/{chunks}", order)
                executed_orders.append(order)
                
                # Calculate and log progress
                executed_quantity = chunk_size * chunk_num
                progress_percent = (chunk_num / chunks) * 100
                elapsed_time = datetime.now() - start_time
                
                logger.info(f"TWAP Progress: {progress_percent:.1f}% complete "
                           f"({executed_quantity:.6f}/{total_quantity} executed) "
                           f"- Elapsed: {elapsed_time.total_seconds():.1f}s")
                
                # Wait for the interval before next chunk (except for the last chunk)
                if chunk_num < chunks:
                    logger.info(f"Waiting {interval_seconds} seconds before next chunk...")
                    time.sleep(interval_seconds)
                
            except BinanceAPIException as e:
                log_api_error(e, f"TWAP chunk {chunk_num} execution")
                logger.warning(f"Chunk {chunk_num} failed, continuing with remaining chunks")
                continue
                
            except BinanceOrderException as e:
                log_api_error(e, f"TWAP chunk {chunk_num} execution")
                logger.warning(f"Chunk {chunk_num} failed, continuing with remaining chunks")
                continue
                
            except Exception as e:
                log_api_error(e, f"TWAP chunk {chunk_num} execution")
                logger.warning(f"Chunk {chunk_num} failed, continuing with remaining chunks")
                continue
        
        # Summary
        total_time = datetime.now() - start_time
        successful_chunks = len(executed_orders)
        total_executed = successful_chunks * chunk_size
        
        if successful_chunks > 0:
            logger.info(f"TWAP strategy completed: {successful_chunks}/{chunks} chunks executed")
            logger.info(f"Total executed: {total_executed:.6f}/{total_quantity} ({(total_executed/total_quantity)*100:.1f}%)")
            logger.info(f"Total execution time: {total_time.total_seconds():.1f} seconds")
            
            # Calculate average execution details
            if successful_chunks > 0:
                total_fees = sum(float(order.get('cumQuote', 0)) for order in executed_orders)
                logger.info(f"Execution summary: {successful_chunks} orders, Total value: {total_fees:.2f} USDT")
        else:
            logger.error("TWAP strategy failed: No chunks were successfully executed")
        
        return executed_orders
        
    except Exception as e:
        log_api_error(e, "TWAP strategy execution")
        return []


def main():
    """
    Main function to handle CLI execution.
    """
    parser = argparse.ArgumentParser(
        description="Execute TWAP (Time-Weighted Average Price) strategy on Binance Testnet",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python src/advanced/twap.py BTCUSDT BUY 0.1 5 10
  python src/advanced/twap.py ETHUSDT SELL 0.5 10 30

Parameter Explanation:
  1. symbol: Trading pair (e.g., BTCUSDT)
  2. side: BUY or SELL
  3. total_quantity: Total amount to execute
  4. chunks: Number of smaller orders to split into
  5. interval_seconds: Time delay between each chunk execution

Strategy Details:
  - Breaks large orders into smaller chunks to reduce market impact
  - Executes chunks at fixed time intervals
  - Uses market orders for immediate execution
  - Provides detailed logging and progress tracking
  - Continues execution even if some chunks fail

Safety Features:
  - Maximum 100 chunks limit
  - Maximum 1 hour interval limit
  - Input validation for all parameters
  - Comprehensive error handling
        """
    )
    
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    parser.add_argument('total_quantity', type=float, help='Total quantity to execute')
    parser.add_argument('chunks', type=int, help='Number of chunks to split the order into')
    parser.add_argument('interval_seconds', type=int, help='Time interval between chunks in seconds')
    
    args = parser.parse_args()
    
    print(f"🎯 Starting TWAP Strategy")
    print(f"Symbol: {args.symbol}")
    print(f"Side: {args.side}")
    print(f"Total Quantity: {args.total_quantity}")
    print(f"Chunks: {args.chunks}")
    print(f"Interval: {args.interval_seconds} seconds")
    print(f"Chunk Size: {args.total_quantity / args.chunks:.6f}")
    print(f"Estimated Duration: {(args.chunks - 1) * args.interval_seconds} seconds")
    print("=" * 50)
    
    # Execute the TWAP strategy
    executed_orders = execute_twap_strategy(
        args.symbol, 
        args.side, 
        args.total_quantity, 
        args.chunks, 
        args.interval_seconds
    )
    
    if executed_orders:
        successful_chunks = len(executed_orders)
        total_executed = (args.total_quantity / args.chunks) * successful_chunks
        
        print(f"\n✅ TWAP strategy completed!")
        print(f"Successful chunks: {successful_chunks}/{args.chunks}")
        print(f"Total executed: {total_executed:.6f}/{args.total_quantity}")
        print(f"Success rate: {(successful_chunks/args.chunks)*100:.1f}%")
        
        print(f"\n📊 Executed Orders:")
        for i, order in enumerate(executed_orders, 1):
            print(f"  Chunk {i}: Order ID {order.get('orderId', 'N/A')} - Status: {order.get('status', 'N/A')}")
        
        print(f"\n📝 Check bot.log for detailed execution logs")
    else:
        print("❌ TWAP strategy failed. No chunks were executed successfully.")
        print("Check bot.log for detailed error information.")
        sys.exit(1)


if __name__ == "__main__":
    main()