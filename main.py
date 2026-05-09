import requests
import time
import re
import json
import os

BOT_TOKEN = "7677253996:AAH1Ib5sZGPC1JUgVhw3kSyo3O-DMYsKgIA
OWNER_CHAT_ID = "7084392138"

WATCHES_FILE = "watches.json"

def load_watches():
    if os.path.exists(WATCHES_FILE):
        try:
            with open(WATCHES_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_watches(watches):
    try:
        with open(WATCHES_FILE, 'w') as f:
            json.dump(watches, f)
    except:
        pass

def send_message(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {"chat_id": chat_id, "text": text}
    try:
        r = requests.post(url, json=data, timeout=10)
        return True
    except:
        return False

def get_ebay_price(url):
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    try:
        r = requests.get(url, headers=headers, timeout=20)
        content = r.text
        match = re.search(r'\$([0-9,]+\.?[0-9]*)', content)
        if match:
            price = match.group(1).replace(',', '')
            return float(price)
        return None
    except:
        return None

def get_updates(offset):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
    params = {"timeout": 20, "offset": offset}
    try:
        r = requests.get(url, params=params, timeout=25)
        return r.json()
    except:
        return {"result": []}

print("🤖 Bot starting...")
send_message(OWNER_CHAT_ID, "✅ Bot is running!")

last_id = 0

while True:
    try:
        updates = get_updates(last_id)
        
        if "result" in updates:
            for update in updates["result"]:
                last_id = update["update_id"] + 1
                
                if "message" in update:
                    msg = update["message"]
                    user_id = str(msg["chat"]["id"])
                    text = msg.get("text", "")
                    username = msg["chat"].get("username", "user")
                    
                    print(f"From {username}: {text}")
                    
                    if text == "/start":
                        send_message(user_id, "Welcome! Send: watch [link] for [price]\nExample: watch https://www.ebay.com/itm/123 for 100")
                        send_message(OWNER_CHAT_ID, f"New user: {username}")
                    
                    elif text.lower().startswith("watch"):
                        try:
                            parts = text.split(" for ")
                            if len(parts) == 2:
                                link = parts[0].replace("watch ", "").strip()
                                target = float(parts[1].strip())
                                
                                watches = load_watches()
                                if user_id not in watches:
                                    watches[user_id] = []
                                watches[user_id].append({"url": link, "target": target})
                                save_watches(watches)
                                
                                send_message(user_id, f"✅ Watching! Target: ${target}")
                                send_message(OWNER_CHAT_ID, f"{username} added watch: ${target}")
                            else:
                                send_message(user_id, "❌ Use format: watch [link] for [price]")
                        except Exception as e:
                            send_message(user_id, "❌ Error. Use: watch [link] for [price]")
                    
                    elif text == "/list":
                        watches = load_watches()
                        if user_id in watches and watches[user_id]:
                            send_message(user_id, f"You have {len(watches[user_id])} active watches")
                        else:
                            send_message(user_id, "No watches. Add one!")
        
        time.sleep(3)
        
    except Exception as e:
        print(f"Error: {e}")
        send_message(OWNER_CHAT_ID, f"⚠️ Error: {e}")
        time.sleep(10)
