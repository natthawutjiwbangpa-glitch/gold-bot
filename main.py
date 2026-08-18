import time
import requests
import threading
from flask import Flask
from datetime import datetime, timedelta, timezone
from tradingview_ta import TA_Handler, Interval

app = Flask(__name__)

# CONFIGURATION
LINE_ACCESS_TOKEN = "XrNBk9qkImqFgasAznrY7Og6nXjxVBmjghwK2yJOFgH9vdJYGb1I6zJSZHTA6TLTDe3wE2QDw0i1ML419Y+1RbDhmZpveDYL8kbu1YWd3XrJt+6w23uk42/4drPgc55OQMXrntKz//n4ZnYVXTYbqgdB04t89/1O/w1cDnyilFU="
LINE_USER_ID = "Ud807d3e4a7ecc1c42dd67e0d355b8556"
CHECK_INTERVAL = 60

def send_line(message):
    url = "https://api.line.me/v2/bot/message/push"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {LINE_ACCESS_TOKEN}"
    }
    payload = {"to": LINE_USER_ID, "messages": [{"type": "text", "text": message}]}
    try:
        requests.post(url, headers=headers, json=payload)
    except Exception as e:
        print(f"Error: {e}")

def analyze_gold():
    handler = TA_Handler(
        symbol="GOLD",
        screener="cfd",
        exchange="TVC",
        interval=Interval.INTERVAL_15_MINUTES
    )
    analysis = handler.get_analysis()
    indicators = analysis.indicators

    price = round(indicators["close"], 2)
    rsi = round(indicators["RSI"], 2)
    recommendation = analysis.summary["RECOMMENDATION"]
    s1 = round(indicators.get("Pivot.M.Classic.S1", price * 0.995), 2)
    r1 = round(indicators.get("Pivot.M.Classic.R1", price * 1.005), 2)
    atr = indicators.get("ATR", 5.0) or 5.0

    signal, action, entry_point, entry_range, sl, tp = None, None, None, None, None, None
    buffer = round(atr * 0.3, 2)

    if "BUY" in recommendation:
        signal = "BUY"
        action = "🟢 ให้เปิดออเดอร์: BUY (ซื้อ)"
        entry_point = price
        entry_range = f"${round(price - buffer, 2)} - ${round(price + buffer, 2)}"
        sl = round(price - (atr * 1.5), 2)
        tp = round(price + (atr * 3.0), 2)
    elif "SELL" in recommendation:
        signal = "SELL"
        action = "🔴 ให้เปิดออเดอร์: SELL (ขาย)"
        entry_point = price
        entry_range = f"${round(price - buffer, 2)} - ${round(price + buffer, 2)}"
        sl = round(price + (atr * 1.5), 2)
        tp = round(price - (atr * 3.0), 2)

    return signal, action, entry_point, entry_range, price, rsi, recommendation, s1, r1, sl, tp

def bot_loop():
    last_signal = None
    print("⚡ Fast Gold Signal Alert Running on Render 24/7...")
    while True:
        try:
            result = analyze_gold()
            if result:
                signal, action, entry_point, entry_range, price, rsi, rec, s1, r1, sl, tp = result
                thai_time = (datetime.now(timezone.utc) + timedelta(hours=7)).strftime('%H:%M:%S')

                if signal and signal != last_signal:
                    emoji = "🚀" if signal == "BUY" else "💥"
                    msg = (
                        f"{emoji} สัญญาณเทรดด่วน (GOLD 15m)\n"
                        f"⏰ เวลา: {thai_time} น.\n\n"
                        f"📌 คำสั่ง: {action}\n"
                        f"🎯 จุดเข้าแนะนำ: ${entry_point}\n"
                        f"📍 โซนราคาที่เข้าได้: {entry_range}\n\n"
                        f"🛑 จุดตัดขาดทุน (SL): ${sl}\n"
                        f"🎁 จุดทำกำไร (TP): ${tp}\n\n"
                        f"📊 RSI: {rsi} | สัญญาณ TV: {rec}\n"
                        f"🛡️ แนวรับ (S1): ${s1} | 🎯 แนวต้าน (R1): ${r1}"
                    )
                    send_line(msg)
                    last_signal = signal
        except Exception as e:
            print(f"Error: {e}")
        time.sleep(CHECK_INTERVAL)

@app.route('/')
def home():
    return "Gold Trading Bot is Running 24/7!"

if __name__ == '__main__':
    threading.Thread(target=bot_loop, daemon=True).start()
    app.run(host='0.0.0.0', port=10000)
