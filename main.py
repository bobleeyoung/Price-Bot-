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
        with open(WATCHES_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_watches(watches):
    with open(WATCHES_FILE, 'w') as f:
        json.dump(watches, f)

def send_message(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {"chat_id": chat_id, "text": text}
    try:
        requests.post(url, json=data, timeout=10)
        return True
    except:
        return False

def get_ebay_price(url):
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        response = requests.get(url, headers=headers, timeout=30)
        content = response.text
        patterns = [
            r'<span class="ux-textspinner__value">\$([\d,]+\.?\d*)</span>',
            r'"price":\s*\{\s*"value":\s*([\d.]+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, content)
            if match:
                price_str = match.group(1).replace(',', '')
                return float(price_str)
        return None
    except:
        return None

def get_updates(offset=None):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
    params = {"timeout": 30, "offset": offset}
    try:
        response = requests.get(url, params=params, timeout=35)
        return response.json()
    except:
        return {"result": []}

def run_bot():
    print("🤖 eBay Price Bot is running for ALL users!")
    send_message(OWNER_CHAT_ID, "✅ Bot started! Accepting ALL users.")
    
    last_update_id = None
    
    while True:
        try:
            updates = get_updates(last_update_id)
            
            if "result" in updates:
                for update in updates["result"]:
                    last_update_id = update["update_id"] + 1
                    
                    if "message" in update:
                        msg = update["message"]
                        user_id = str(msg["chat"]["id"])
                        text = msg.get("text", "")
                        username = msg["chat"].get("username", "Unknown")
                        
                        print(f"📩 User: {username} ({user_id}) said: {text}")
                        
                        # Handle /start - ALL USERS WELCOME
                        if text == "/start":
                            welcome = """Welcome to eBay Price Alert Bot! 🚀

Send me:
watch [eBay link] for [price]

Example:
watch https://www.ebay.com/itm/123456789 for 100

I will alert you when price drops below your target!"""
                            send_message(user_id, welcome)
                            send_message(OWNER_CHAT_ID, f"📌 New user: @{username} ({user_id})")
                        
                        # Handle watch command - ALL USERS CAN ADD
                        elif text.lower().startswith("watch"):
                            parts = text.split(" for ")
                            if len(parts) == 2:
                                link_part = parts[0].replace("watch ", "").strip()
                                try:
                                    target = float(parts[1].strip())
                                except:
                                    send_message(user_id, "❌ Please use a number for price.")
                                    continue
                                
                                watches = load_watches()
                                if user_id not in watches:
                                    watches[user_id] = []
                                
                                watches[user_id].append({
                                    "url": link_part,
                                    "target": target,
                                    "name": link_part.split("/")[-1][:30],
                                    "added": time.strftime("%Y-%m-%d %H:%M:%S")
                                })
                                save_watches(watches)
                                
                                send_message(user_id, f"✅ Watching added!\nTarget: ${target}\nI will alert you when price drops.")
                                send_message(OWNER_CHAT_ID, f"📌 @{username} added watch at ${target}")
                        
                        # Handle /list
                        elif text == "/list":
                            watches = load_watches()
                            if user_id in watches and watches[user_id]:
                                msg = "📋 Your watchlist:\n"
                                for i, w in enumerate(watches[user_id][:5]):
                                    msg += f"\n{i+1}. Target: ${w['target']}"
                                send_message(user_id, msg)
                            else:
                                send_message(user_id, "📭 Your watchlist is empty.")
                        
                        # Handle /help
                        elif text == "/help":
                            help_msg = """Commands:
/start - Start bot
/watch [link] for [price] - Add product
/list - See your watches
/help - This message"""
                            send_message(user_id, help_msg)
            
            time.sleep(2)
            
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(10)

if __name__ == "__main__":
    run_bot()
