# client.py
# this is the file that actually talks to Binance
# I kept all the messy signing and HTTP stuff in here
# so the rest of the code doesn't have to deal with it

import time
import hmac
import hashlib
import requests
from bot.logging_config import logger

# IMPORTANT: this is the testnet URL, not the real one
# the real URL is api.binance.com - never use that here or you'll trade real money
BASE_URL = "https://testnet.binancefuture.com"


class BinanceClient:
    def __init__(self, api_key, secret_key):
        self.api_key = api_key
        self.secret_key = secret_key

        # Binance wants the API key in every request header
        self.headers = {
            "X-MBX-APIKEY": self.api_key
        }

    def _sign_request(self, params):
        """
        Binance won't accept private requests unless you sign them.
        Basically you take all your params, turn them into a string,
        then run that string through HMAC-SHA256 using your secret key.
        I learned this from the Binance API docs - took a while to figure out.
        """
        # Binance checks the timestamp to make sure the request isn't too old
        # if it's more than 5 seconds old it gets rejected
        params["timestamp"] = int(time.time() * 1000)  # needs to be in milliseconds

        # join all params like: symbol=BTCUSDT&side=BUY&quantity=0.01&timestamp=...
        query_string = "&".join([f"{key}={val}" for key, val in params.items()])

        # this is the actual signing part
        signature = hmac.new(
            self.secret_key.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

        params["signature"] = signature
        return params

    def send_order(self, order_params):
        """
        Takes the order details as a dict and sends them to Binance.
        Returns whatever Binance sends back (usually order ID, status, etc).
        Raises an error if something goes wrong so the caller can handle it.
        """
        url = f"{BASE_URL}/fapi/v1/order"

        signed_params = self._sign_request(order_params)

        # log before sending so I can see exactly what went out
        logger.debug(f"Sending order to: {url}")
        logger.debug(f"Params being sent: {order_params}")

        try:
            response = requests.post(url, headers=self.headers, params=signed_params, timeout=10)

            logger.debug(f"Got back status code: {response.status_code}")
            logger.debug(f"Response body: {response.text}")

            # if Binance returned a 4xx or 5xx status, this raises an exception
            response.raise_for_status()

            return response.json()

        except requests.exceptions.Timeout:
            logger.error("Request timed out - took longer than 10 seconds")
            raise ConnectionError("Request timed out. Check your internet and try again.")

        except requests.exceptions.ConnectionError:
            logger.error("Couldn't connect to Binance at all - probably no internet")
            raise ConnectionError("Can't reach Binance. Are you connected to the internet?")

        except requests.exceptions.HTTPError as err:
            # Binance is pretty good about including a helpful error message in the response body
            error_body = response.json() if response.text else {}
            error_msg = error_body.get("msg", str(err))
            logger.error(f"Binance API error: {error_msg} (code: {error_body.get('code', 'unknown')})")
            raise RuntimeError(f"Binance rejected the order: {error_msg}")
