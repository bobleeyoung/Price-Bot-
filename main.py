
import requests
import re
import time
import os

# =========================
# CONFIG
# =========================

BOT_TOKEN = os.getenv("BOT_TOKEN")

ADMIN_ID = "7084392138"

# Store user watches
user_watches = {}

# =========================
# SEND MESSAGE
# =========================

def send(chat_id, message):
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

        data = {
            "chat_id": chat_id,
            "text": message
        }

        requests.post(url, json=data)

        print(f"Sent to {chat_id}")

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
            timeout=15
        )

        content = response.text

        patterns = [
            r'"price":\{"value":(\d+\.?\d*)',
            r'itemprop="price" content="(\d+\.?\d*)"',
            r'<span class="notranslate" itemprop="price">\$(\d+\.?\d*)</span>',
        ]

        for pattern in patterns:
            match = re.search(pattern, content)

            if match:
                return float(match.group(1))

        return None

    except Exception as e:
        print(f"Price error: {e}")
        return None

# =========================
# STARTUP
# =========================

print("=" * 40)
print("eBay PRICE BOT RUNNING")
print("=" * 40)

last_id = 0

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
                "offset": last_id + 1,
                "timeout": 10
            }
        )

        data = response.json()

        # =========================
        # HANDLE MESSAGES
        # =========================

        if data.get("ok") and data.get("result"):

            for update in data["result"]:

                last_id = update["update_id"]

                message = update.get("message")

                if not message:
                    continue

                text = message.get("text", "")
                text_lower = text.lower()

                user_id = str(message["from"]["id"])

                username = message["from"].get(
                    "username",
                    "unknown"
                )

                print(f"Message: {text}")

                # =========================
                # START COMMAND
                # =========================

                if text_lower == "/start":

                    welcome = """
🤖 Welcome to eBay Price Alert Bot

Send:

watch [eBay link] for [price]

Example:

watch https://www.ebay.com/itm/123456789 for 100

Commands:
/list - show watches
/help - help menu
                    """

                    send(user_id, welcome)

                    send(
                        ADMIN_ID,
                        f"New user: @{username}"
                    )

                # =========================
                # HELP
                # =========================

                elif text_lower == "/help":

                    help_text = """
Commands:

watch [link] for [price]

Example:
watch https://ebay.com/item for 150

/list - show watches
                    """

                    send(user_id, help_text)

                # =========================
                # LIST WATCHES
                # =========================

                elif text_lower == "/list":

                    if (
                        user_id in user_watches
                        and user_watches[user_id]
                    ):

                        msg = "📋 Your watches:\n\n"

                        for i, w in enumerate(
                            user_watches[user_id],
                            1
                        ):

                            msg += (
                                f"{i}. "
                                f"Target: ${w['target']}\n"
                            )

                        send(user_id, msg)

                    else:
                        send(
                            user_id,
                            "No active watches."
                        )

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

                        target = float(
                            price_match.group(1)
                        )

                        current = get_ebay_price(
                            product_url
                        )

                        if current:

                            if current <= target:

                                send(
                                    user_id,
                                    f"""
🚨 PRICE ALERT

Current: ${current}

Target: ${target}

{product_url}
                                    """
                                )

                            else:

                                drop_needed = round(
                                    current - target,
                                    2
                                )

                                send(
                                    user_id,
                                    f"""
✅ Watching product

Current: ${current}

Target: ${target}

Need drop: ${drop_needed}
                                    """
                                )

                        else:

                            send(
                                user_id,
                                "⚠️ Could not detect current price yet, but watch added."
                            )

                        # SAVE WATCH

                        if user_id not in user_watches:
                            user_watches[user_id] = []

                        user_watches[user_id].append({
                            "url": product_url,
                            "target": target,
                            "last_check": time.time()
                        })

                    else:

                        send(
                            user_id,
                            "Usage:\nwatch [eBay link] for [price]"
                        )

                # =========================
                # UNKNOWN COMMAND
                # =========================

                else:

                    send(
                        user_id,
                        "❓ Unknown command. Send /help"
                    )

        # =========================
        # CHECK WATCHES
        # =========================

        now = time.time()

        for uid, watches in list(user_watches.items()):

            for w in watches[:]:

                # check every 30 minutes

                if now - w["last_check"] >= 1800:

                    w["last_check"] = now

                    current = get_ebay_price(
                        w["url"]
                    )

                    if current:

                        print(
                            f"Checked: ${current}"
                        )

                        if current <= w["target"]:

                            send(
                                uid,
                                f"""
🚨 PRICE DROPPED

Current: ${current}

Target: ${w['target']}

{w['url']}
                                """
                            )

                            watches.remove(w)

                            send(
                                ADMIN_ID,
                                f"Alert sent to {uid}"
                            )

        # =========================
        # LOOP DELAY
        # =========================

        time.sleep(5)

    except Exception as e:

        print(f"MAIN ERROR: {e}")

        time.sleep(10)
