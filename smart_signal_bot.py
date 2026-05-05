# signal-bot
Telegram auto signal bot
import os
import requests
from datetime import datetime, timedelta

# ===== SETTINGS =====
SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT"]
TIMEFRAME = "5m"

# ===== বাংলাদেশ সময় =====
def get_bd_time():
    now = datetime.utcnow() + timedelta(hours=6)
    return now.strftime("%Y-%m-%d %H:%M:%S")

# ===== Binance Data =====
def get_klines(symbol):
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={TIMEFRAME}&limit=50"
    data = requests.get(url).json()
    closes = [float(c[4]) for c in data]
    return closes

# ===== RSI =====
def calculate_rsi(closes, period=14):
    gains, losses = [], []

    for i in range(1, len(closes)):
        diff = closes[i] - closes[i-1]
        gains.append(max(diff, 0))
        losses.append(abs(min(diff, 0)))

    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period

    if avg_loss == 0:
        return 100

    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

# ===== EMA =====
def calculate_ema(closes, period):
    ema = closes[0]
    k = 2 / (period + 1)

    for price in closes:
        ema = price * k + ema * (1 - k)

    return ema

# ===== SIGNAL =====
def generate_signal():
    for symbol in SYMBOLS:
        closes = get_klines(symbol)

        rsi = calculate_rsi(closes)
        ema9 = calculate_ema(closes[-9:], 9)
        ema21 = calculate_ema(closes[-21:], 21)

        price = closes[-1]

        if rsi < 30 and ema9 > ema21:
            return f"""
🔥 BUY SIGNAL

📊 Pair: {symbol}
💰 Price: {price}
⏰ Time: {get_bd_time()} (BD)
📈 Direction: UP
"""

        elif rsi > 70 and ema9 < ema21:
            return f"""
🔥 SELL SIGNAL

📊 Pair: {symbol}
💰 Price: {price}
⏰ Time: {get_bd_time()} (BD)
📉 Direction: DOWN
"""

    return None

# ===== Telegram =====
def send_to_telegram(msg):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    requests.post(url, data={"chat_id": chat_id, "text": msg})

# ===== Main =====
def main():
    signal = generate_signal()

    if signal:
        send_to_telegram(signal)
        print("Signal sent!")
    else:
        print("No signal")

if __name__ == "__main__":
    main()
