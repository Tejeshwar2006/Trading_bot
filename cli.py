#!/usr/bin/env python3
# cli.py
# this is the main file - run this from the terminal to place orders
# it reads whatever flags you pass in, validates them, then calls the right function

import argparse
import os
from dotenv import load_dotenv

from bot.client import BinanceClient
from bot.orders import place_market_order, place_limit_order, show_order_result
from bot.validators import validate_all_inputs
from bot.logging_config import logger

# load the .env file so I don't have to hardcode my API keys
# (hardcoding secrets is a bad habit I'm trying to avoid)
load_dotenv()


def get_api_keys():
    """
    reads API keys from environment variables instead of hardcoding them
    you set these in a .env file - see README for how to do that
    """
    my_api_key = os.getenv("BINANCE_API_KEY")
    my_secret = os.getenv("BINANCE_SECRET_KEY")

    if not my_api_key or not my_secret:
        raise EnvironmentError(
            "Couldn't find API keys! Make sure your .env file has these two lines:\n"
            "  BINANCE_API_KEY=your_key_here\n"
            "  BINANCE_SECRET_KEY=your_secret_here"
        )

    return my_api_key, my_secret


def build_argument_parser():
    """
    sets up all the --flags the user can pass in from the terminal
    argparse handles the parsing automatically which is pretty convenient
    """
    parser = argparse.ArgumentParser(
        description="Simple Binance Futures Testnet Bot - places market and limit orders",
        epilog="Example: python cli.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.01"
    )

    parser.add_argument(
        "--symbol",
        required=True,
        help="Which coin to trade, e.g. BTCUSDT or ETHUSDT"
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL", "buy", "sell"],  # accept lowercase too, I handle the .upper() in validators
        help="BUY or SELL"
    )
    parser.add_argument(
        "--type",
        required=True,
        dest="order_type",  # 'type' is a built-in Python name so I renamed it to avoid confusion
        choices=["MARKET", "LIMIT", "market", "limit"],
        help="MARKET or LIMIT"
    )
    parser.add_argument(
        "--qty",
        required=True,
        help="How much to buy/sell, e.g. 0.01"
    )
    parser.add_argument(
        "--price",
        required=False,
        default=None,
        help="Target price for LIMIT orders - not needed for MARKET"
    )

    return parser


def print_order_summary(coin, side, order_type, amount, price):
    """shows a summary of what we're about to send before we actually send it"""
    print("\n" + "-" * 45)
    print("           ORDER SUMMARY")
    print("-" * 45)
    print(f"  Symbol     : {coin}")
    print(f"  Side       : {side}")
    print(f"  Type       : {order_type}")
    print(f"  Quantity   : {amount}")
    if price:
        print(f"  Price      : ${price}")
    print("-" * 45)


def run():
    """
    main function - this is what runs when you call the script
    the flow is: parse args -> validate -> connect -> place order -> show result
    """
    parser = build_argument_parser()
    args = parser.parse_args()

    # step 1: validate everything before touching the API
    # this will throw a clear error message if anything looks wrong
    try:
        coin, side, order_type, amount, price = validate_all_inputs(
            args.symbol,
            args.side,
            args.order_type,
            args.qty,
            args.price
        )
    except ValueError as e:
        print(f"\n  Input error: {e}\n")
        logger.error(f"Validation failed: {e}")
        return  # stop here, no point going further

    # step 2: show what we're about to do
    print_order_summary(coin, side, order_type, amount, price)
    logger.info(f"Starting order: {order_type} {side} {amount} {coin}")

    # step 3: load API keys and connect to Binance
    try:
        api_key, secret_key = get_api_keys()
    except EnvironmentError as e:
        print(f"\n  Setup error: {e}\n")
        logger.error(f"API key error: {e}")
        return

    client = BinanceClient(api_key, secret_key)

    # step 4: place the order based on type
    try:
        if order_type == "MARKET":
            result = place_market_order(client, coin, side, amount)
        else:
            # it's a LIMIT order - price is guaranteed to exist here because validators checked
            result = place_limit_order(client, coin, side, amount, price)

        # step 5: show what came back
        show_order_result(result)
        print("  Done! Check bot.log for full details.\n")

    except (ConnectionError, RuntimeError) as e:
        # these are the errors I raise in client.py when something goes wrong
        print(f"\n  Something went wrong: {e}\n")
        logger.error(f"Order failed: {e}")

    except Exception as e:
        # catch-all just in case something unexpected happens
        print(f"\n  Unexpected error: {e}\n")
        logger.exception(f"Unexpected error during order placement: {e}")


# only runs if you call this file directly
# doesn't run if something else imports it (good practice apparently)
if __name__ == "__main__":
    run()
