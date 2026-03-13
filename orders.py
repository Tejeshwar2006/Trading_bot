# orders.py
# this is where I actually build and send the orders
# market and limit orders need slightly different params so I split them into two functions

from bot.client import BinanceClient
from bot.logging_config import logger


def place_market_order(client: BinanceClient, coin, side, amount):
    """
    Market order = buy/sell right now at whatever price is available.
    No price needed, Binance figures that out automatically.
    These usually fill instantly which is why I tested with this one first.
    """
    logger.info(f"Placing MARKET {side} order: {amount} {coin}")

    order_info = {
        "symbol": coin,
        "side": side,
        "type": "MARKET",
        "quantity": amount,
        # no price here - market orders don't need one
    }

    result = client.send_order(order_info)
    return result


def place_limit_order(client: BinanceClient, coin, side, amount, price):
    """
    Limit order = only fill this when price hits my target.
    I have to include a price and also timeInForce.
    GTC means 'Good Till Cancelled' - the order just sits there until it fills or I cancel it.
    I looked this up because I didn't know what GTC meant at first.
    """
    logger.info(f"Placing LIMIT {side} order: {amount} {coin} at ${price}")

    order_info = {
        "symbol": coin,
        "side": side,
        "type": "LIMIT",
        "quantity": amount,
        "price": price,
        "timeInForce": "GTC",  # keeps the order open until it fills - required for limit orders
    }

    result = client.send_order(order_info)
    return result


def show_order_result(result):
    """
    Prints the important bits from the API response in a readable way.
    The raw response has a lot of fields so I just picked the useful ones.
    """
    print("\n" + "=" * 45)
    print("         ORDER PLACED SUCCESSFULLY!")
    print("=" * 45)
    print(f"  Order ID     : {result.get('orderId', 'N/A')}")
    print(f"  Symbol       : {result.get('symbol', 'N/A')}")
    print(f"  Side         : {result.get('side', 'N/A')}")
    print(f"  Type         : {result.get('type', 'N/A')}")
    print(f"  Status       : {result.get('status', 'N/A')}")
    print(f"  Qty Ordered  : {result.get('origQty', 'N/A')}")
    print(f"  Qty Filled   : {result.get('executedQty', 'N/A')}")

    # avgPrice is only set if the order actually filled
    # for limit orders that are still waiting it'll just show the target price instead
    avg_price = result.get("avgPrice", "0")
    if avg_price and float(avg_price) > 0:
        print(f"  Avg Price    : ${avg_price}")
    else:
        print(f"  Limit Price  : ${result.get('price', 'N/A')}")

    print("=" * 45 + "\n")

    logger.info(f"Order done: ID={result.get('orderId')}, Status={result.get('status')}, Filled={result.get('executedQty')}")
