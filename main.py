
import requests
import re
import time

BOT_TOKEN = "7677253996:AAH1Ib5sZGPC1JUgVhw3kSyo3O-DMYsKgIA"
YOUR_CHAT_ID = "7084392138"

user_watches = {}

def send(chat_id, message):
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        data = {"chat_id": chat_id, "text": message}
        requests.post(url, json=data)
        print(f"Sent: {message[:40]}")
    except Exception as e:
        print(f"Send error: {e}")

def get_ebay_price(url):
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        response = requests.get(url, headers=headers, timeout=15)
        content = response.text

        patterns = [
            r'"price":\{"value":(\d+\.?\d*)',
            r'<span class="notranslate" itemprop="price">\$(\d+\.?\d*)</span>',
            r'itemprop="price" content="(\d+\.?\d*)"',
            r'<div class="x-price-primary">\$(\d+\.?\d*)</div>'
        ]

        for pattern in patterns:
            match = re.search(pattern, content)
            if match:
                return float(match.group(1))
        return None
    except Exception as e:
        print(f"eBay error: {e}")
        return None

print("=" * 40)
print("eBay PRICE BOT RUNNING")
print("=" * 40)
send(YOUR_CHAT_ID, "✅ eBay Bot is running! Send /start")

last_id = 0

while True:
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
        r = requests.get(url, params={"offset": last_id + 1, "timeout": 10})
        data = r.json()

        if data.get("ok") and data.get("result"):
            for update in data["result"]:
                last_id = update["update_id"]
                msg = update.get("message")
                if msg:
                    text = msg.get("text", "").lower()
                    user_id = str(msg["from"]["id"])
                    username = msg["from"].get("username", "unknown")

                    print(f"Message from {username}: {text[:40]}")

                    if text == "/start":
                        welcome = """🤖 eBay Price Alert Bot

Send me:
watch [eBay link] for [price]

Example:
watch https://www.ebay.com/itm/123456789 for 100

I will alert you when price drops below your target!"""
                        send(user_id, welcome)
                        send(YOUR_CHAT_ID, f"New user: @{username}")

                    elif "watch" in text and "ebay" in text:
                        url_match = re.search(r'(https?://[^\s]+)', text)
                        price_match = re.search(r'for\s+(\d+(?:\.\d+)?)', text)

                        if url_match and price_match:
                            product_url = url_match.group(1)
                            target = float(price_match.group(1))

                            # Check price immediately
                            current = get_ebay_price(product_url)

                            if current:
                                if current <= target:
                                    send(user_id, f"🚨 PRICE ALERT!\nCurrent: ${current}\nTarget: ${target}\nSave: ${target - current}\n\n{product_url}")
                                else:
                                    send(user_id, f"✅ Watching!\nCurrent: ${current}\nTarget: ${target}\nNeed drop: ${current - target}")

                                    if user_id not in user_watches:
                                        user_watches[user_id] = []
                                    user_watches[user_id].append({"url": product_url, "target": target, "last": time.time()})
                            else:
                                send(user_id, f"✅ Watch added for ${target}. I will monitor price.")
                                if user_id not in user_watches:
                                    user_watches[user_id] = []
                                user_watches[user_id].append({"url": product_url, "target": target, "last": time.time()})
                        else:
                            send(user_id, "Send: watch [eBay URL] for [price]")

                    elif text == "/list":
                        if user_id in user_watches and user_watches[user_id]:
                            msg = "Your watches:\n"
                            for i, w in enumerate(user_watches[user_id], 1):
                                msg += f"{i}. Target: ${w['target']}\n"
                            send(user_id, msg)
                        else:
                            send(user_id, "No active watches.")

        # Check prices every 30 minutes
        now = time.time()
        for uid, watches in list(user_watches.items()):
            for w in watches[:]:
                if now - w["last"] >= 1800:
                    w["last"] = now
                    current = get_ebay_price(w["url"])
                    if current and current <= w["target"]:
                        send(uid, f"🚨 PRICE DROPPED!\nCurrent: ${current}\nTarget: ${w['target']}\nSave: ${w['target'] - current}\n\n{w['url']}")
                        user_watches[uid].remove(w)
                        send(YOUR_CHAT_ID, f"Alert sent to {uid}")

        time.sleep(5)

    except Exception as e:
        print(f"Error: {e}")
        time.sleep(10)
