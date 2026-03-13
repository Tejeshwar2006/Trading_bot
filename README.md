# Binance Futures Testnet Trading Bot

A simple Python bot that places market and limit orders on the Binance Futures Testnet. Built as part of a developer application task.

---

## Setup

### 1. Get Testnet API keys
1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in and go to **API Management**
3. Create a new API key and copy both the **API Key** and **Secret Key**

### 2. Clone and install
```bash
git clone <your-repo-url>
cd trading_bot
pip install -r requirements.txt
```

### 3. Create your `.env` file
Create a file called `.env` in the root folder and add your keys:
```
BINANCE_API_KEY=paste_your_api_key_here
BINANCE_SECRET_KEY=paste_your_secret_key_here
```
> Don't commit this file to GitHub — it contains your private keys.

---

## How to Run

### Place a MARKET order
```bash
# Buy 0.01 BTC at market price
python cli.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.01

# Sell 0.01 BTC at market price
python cli.py --symbol BTCUSDT --side SELL --type MARKET --qty 0.01
```

### Place a LIMIT order
```bash
# Buy 0.01 BTC only if price drops to $30,000
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --qty 0.01 --price 30000

# Sell 0.01 ETH if price hits $2,500
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --qty 0.1 --price 2500
```

---

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py          # handles talking to the Binance API (signing, sending requests)
    orders.py          # builds market and limit orders, prints the result
    validators.py      # checks user input before anything gets sent
    logging_config.py  # sets up logging to terminal + bot.log file
  cli.py               # entry point - run this from the terminal
  .env                 # your API keys (don't commit this!)
  requirements.txt
  README.md
```

---

## Assumptions
- Only USDT-M futures are supported (that's what the testnet is)
- Limit orders use `timeInForce=GTC` (Good Till Cancelled) by default
- All logs are saved to `bot.log` in the root folder
- Tested on Python 3.10+
