import hashlib
import hmac
import time
import requests
from urllib.parse import urlencode
from typing import Any, Dict


class BinanceAPIError(Exception):
    """
    Raised when the Binance API returns an error response (non-200 HTTP code).
    """
    def __init__(self, code: int, message: str, status_code: int = 400):
        super().__init__(f"Binance API Error: Code={code}, Msg={message} (HTTP {status_code})")
        self.code = code
        self.message = message
        self.status_code = status_code


class BinanceNetworkError(Exception):
    """
    Raised when connection issues, timeouts, or DNS failures occur.
    """
    pass


class BinanceFuturesClient:
    """
    Client for interacting with the Binance Futures Testnet API.
    """
    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = "https://demo-fapi.binance.com"
    ):
        if not api_key or not api_secret:
            raise ValueError("Both API key and API secret must be provided.")
        
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        })

    def _sign_payload(self, params: Dict[str, Any]) -> str:
        """
        Appends the current timestamp and signs the parameters using HMAC-SHA256.
        """
        # Inject timestamp in milliseconds
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        
        return f"{query_string}&signature={signature}"

    def send_signed_request(
        self,
        method: str,
        endpoint: str,
        params: Dict[str, Any] | None = None
    ) -> Dict[str, Any]:
        """
        Sends an authenticated request to Binance Futures API.
        """
        if params is None:
            params = {}

        # Set default recvWindow if not provided
        if "recvWindow" not in params:
            params["recvWindow"] = 5000

        url = f"{self.base_url}{endpoint}"
        method = method.upper()

        try:
            signed_query = self._sign_payload(params)
            
            if method == "POST":
                response = self.session.post(url, data=signed_query, timeout=15)
            elif method == "GET":
                response = self.session.get(f"{url}?{signed_query}", timeout=15)
            elif method == "DELETE":
                response = self.session.delete(f"{url}?{signed_query}", timeout=15)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            return self._handle_response(response)

        except requests.exceptions.Timeout as e:
            raise BinanceNetworkError(f"Request timed out: {e}")
        except requests.exceptions.ConnectionError as e:
            raise BinanceNetworkError(f"Failed to connect to the server: {e}")
        except requests.exceptions.RequestException as e:
            raise BinanceNetworkError(f"Network error occurred: {e}")

    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        """
        Parses JSON response and raises BinanceAPIError if necessary.
        """
        try:
            data = response.json()
        except ValueError:
            raise BinanceNetworkError(
                f"Invalid JSON response from server. Status code: {response.status_code}. Response: {response.text[:200]}"
            )

        if response.status_code != 200:
            code = data.get("code", -1)
            msg = data.get("msg", "Unknown API error")
            raise BinanceAPIError(code=code, message=msg, status_code=response.status_code)

        return data

    def test_connection(self) -> None:
        """
        Tests the API credentials and connection by fetching account info.
        """
        try:
            self.send_signed_request("GET", "/fapi/v2/account")
        except BinanceAPIError as e:
            if e.code == -1022 or e.status_code == 401:
                raise BinanceAPIError(e.code, "Authentication failed. Check your API Key and Secret.", e.status_code)
            raise
