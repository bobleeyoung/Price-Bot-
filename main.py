import requests
import re
import time
import os

# =========================
# TELEGRAM BOT TOKEN
# =========================
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Your Telegram ID
ADMIN_ID = "7084392138"

# Store user watches
user_watches = {}

# =========================
# SEND MESSAGE FUNCTION
# =========================
def send(chat_id, message):
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

        data = {
            "chat_id": chat_id,
            "text": message
        }

        requests.post(url, json=data, timeout=15)

        print(f"Sent message to {chat_id}")

    except Exception as e:
        print(f"Send error: {e}")

# =========================
# GET EBAY PRICE
# =========================
def get_ebay_price(url):
    try:
        headers = {
            "User-Agent": "Mozilla/5.0"
        }

        response = requests.get(
            url,
            headers=headers,
            timeout=20
        )

        html = response.text

        patterns = [
            r'"price":"?(\d+\.?\d*)',
            r'"value":"?(\d+\.?\d*)',
            r'itemprop="price" content="(\d+\.?\d*)"',
            r'US \$([0-9,.]+)',
            r'\$(\d+\.?\d*)'
        ]

        for pattern in patterns:
            match = re.search(pattern, html)

            if match:
                price = match.group(1).replace(",", "")
                return float(price)

        return None

    except Exception as e:
        print(f"Price error: {e}")
        return None

# =========================
# START BOT
# =========================
print("=" * 50)
print("EBAY PRICE BOT RUNNING")
print("=" * 50)

send(ADMIN_ID, "✅ eBay Bot is now ONLINE on Railway!")

last_update_id = 0

# =========================
# MAIN LOOP
# =========================
while True:

    try:

        # =========================
        # GET TELEGRAM UPDATES
        # =========================
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"

        response = requests.get(
            url,
            params={
                "offset": last_update_id + 1,
                "timeout": 20
            },
            timeout=25
        )

        data = response.json()

        if data.get("ok"):

            for update in data["result"]:

                last_update_id = update["update_id"]

                if "message" not in update:
                    continue

                message = update["message"]

                text = message.get("text", "")
                user_id = str(message["chat"]["id"])
                username = message["from"].get("username", "unknown")

                print(f"Message from @{username}: {text}")

                text_lower = text.lower()

                # =========================
                # /START
                # =========================
                if text_lower == "/start":

                    welcome = """
🤖 eBay Price Alert Bot

Send:

watch [ebay_link] for [price]

Example:
watch https://www.ebay.com/itm/123456 for 100

Commands:
/start
/list

I will notify you when price drops.
"""

                    send(user_id, welcome)

                    send(
                        ADMIN_ID,
                        f"👤 New user started bot: @{username}"
                    )

                # =========================
                # /LIST
                # =========================
                elif text_lower == "/list":

                    if (
                        user_id in user_watches
                        and len(user_watches[user_id]) > 0
                    ):

                        msg = "📋 Your Watches:\n\n"

                        for i, watch in enumerate(user_watches[user_id], 1):

                            msg += (
                                f"{i}. "
                                f"Target: ${watch['target']}\n"
                                f"{watch['url']}\n\n"
                            )

                        send(user_id, msg)

                    else:
                        send(user_id, "❌ No active watches.")

                # =========================
                # WATCH COMMAND
                # =========================
                elif (
                    "watch" in text_lower
                    and "ebay" in text_lower
                ):

                    url_match = re.search(
                        r'(https?://[^\s]+)',
                        text
                    )

                    price_match = re.search(
                        r'for\s+(\d+(?:\.\d+)?)',
                        text_lower
                    )

                    if url_match and price_match:

                        product_url = url_match.group(1)
                        target_price = float(
                            price_match.group(1)
                        )

                        current_price = get_ebay_price(product_url)

                        # =========================
                        # IF PRICE FOUND
                        # =========================
                        if current_price:

                            if current_price <= target_price:

                                send(
                                    user_id,
                                    f"""
🚨 PRICE ALERT!

Current: ${current_price}
Target: ${target_price}

{product_url}
"""
                                )

                            else:

                                if user_id not in user_watches:
                                    user_watches[user_id] = []

                                user_watches[user_id].append({
                                    "url": product_url,
                                    "target": target_price,
                                    "last_check": time.time()
                                })

                                send(
                                    user_id,
                                    f"""
✅ Watch Added

Current: ${current_price}
Target: ${target_price}

Need drop:
${round(current_price - target_price, 2)}
"""
                                )

                        # =========================
                        # IF PRICE NOT FOUND
                        # =========================
                        else:

                            if user_id not in user_watches:
                                user_watches[user_id] = []

                            user_watches[user_id].append({
                                "url": product_url,
                                "target": target_price,
                                "last_check": time.time()
                            })

                            send(
                                user_id,
                                "✅ Watch saved. "
                                "Price not found yet."
                            )

                    else:

                        send(
                            user_id,
                            """
❌ Wrong format.

Use:
watch [ebay_link] for [price]
"""
                        )

        # =========================
        # CHECK WATCHES
        # =========================
        current_time = time.time()

        for uid in list(user_watches.keys()):

            watches = user_watches[uid]

            for watch in watches[:]:

                # Check every 30 mins
                if current_time - watch["last_check"] >= 1800:

                    watch["last_check"] = current_time

                    current_price = get_ebay_price(
                        watch["url"]
                    )

                    print(
                        f"Checking price for {uid}"
                    )

                    if (
                        current_price
                        and current_price <= watch["target"]
                    ):

                        send(
                            uid,
                            f"""
🚨 PRICE DROPPED!

Current: ${current_price}
Target: ${watch['target']}

{watch['url']}
"""
                        )

                        watches.remove(watch)

                        send(
                            ADMIN_ID,
                            f"✅ Alert sent to {uid}"
                        )

        time.sleep(5)

    except Exception as e:

        print(f"MAIN LOOP ERROR: {e}")

        time.sleep(10)
