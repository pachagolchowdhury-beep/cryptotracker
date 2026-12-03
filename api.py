import json
import time

import pandas as pd
import websocket


SYMBOLS = ["btcusdt", "ethusdt", "bnbusdt"]
STREAMS = "/".join(f"{symbol}@kline_1m" for symbol in SYMBOLS)
URL = f"wss://stream.binance.com:9443/stream?streams={STREAMS}"


def parse_message(message):
    payload = json.loads(message)["data"]
    kline = payload["k"]
    return pd.DataFrame(
        [
            {
                "timestamp": pd.to_datetime(payload["E"], unit="ms"),
                "symbol": payload["s"],
                "open": float(kline["o"]),
                "high": float(kline["h"]),
                "low": float(kline["l"]),
                "close": float(kline["c"]),
                "volume": float(kline["v"]),
            }
        ]
    )


def on_message(_ws, message):
    try:
        df = parse_message(message)
        print(df.to_string(index=False), flush=True)
    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
        print(f"Could not parse WebSocket message: {error}", flush=True)


def on_error(_ws, error):
    print(f"Connection error: {error}", flush=True)


def on_close(_ws, status_code, message):
    print(f"Connection closed: status={status_code}, message={message}", flush=True)


def on_open(_ws):
    print("Connected. Waiting for prices...", flush=True)


def run():
    while True:
        ws = websocket.WebSocketApp(
            URL,
            on_open=on_open,
            on_message=on_message,
            on_error=on_error,
            on_close=on_close,
        )
        ws.run_forever()
        time.sleep(5)


if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        print("\nStopped.")