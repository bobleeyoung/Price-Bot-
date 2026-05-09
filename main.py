import requests
import time

BOT_TOKEN = "7677253996:AAH1Ib5sZGPC1JUgVhw3kSyo3O-DMYsKgIA
OWNER_CHAT_ID = "7084392138"

def send_message(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {"chat_id": chat_id, "text": text}
    try:
        requests.post(url, json=data, timeout=10)
        return True
    except:
        return False

print("Simple bot starting...")
send_message(OWNER_CHAT_ID, "✅ Simple bot is running!")

last_id = 0

while True:
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
        params = {"timeout": 10, "offset": last_id}
        response = requests.get(url, params=params, timeout=15)
        data = response.json()
        
        if "result" in data:
            for update in data["result"]:
                last_id = update["update_id"] + 1
                
                if "message" in update:
                    user_id = update["message"]["chat"]["id"]
                    text = update["message"].get("text", "")
                    
                    print(f"Got message: {text}")
                    
                    if text == "/start":
                        send_message(user_id, "Hello! Bot is working.")
                        send_message(OWNER_CHAT_ID, f"New user: {user_id}")
        
        time.sleep(2)
        
    except Exception as e:
        print(f"Error: {e}")
        time.sleep(5)
