"""
Sends alerts. Console output always works. Telegram is optional --
set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID as environment variables
(or in a .env file) to also get push notifications on your phone.

Setting up a Telegram bot (free, 5 minutes):
  1. Message @BotFather on Telegram, send /newbot, follow the prompts.
     It gives you a bot token.
  2. Message your new bot anything, then visit
     https://api.telegram.org/bot<TOKEN>/getUpdates
     to find your chat id in the JSON response.
  3. Put both values in a .env file (see .env.example).
"""
import os
import requests

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")


def notify(saved_search_name, listing):
    _notify_console(saved_search_name, listing)
    if TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID:
        _notify_telegram(saved_search_name, listing)


def _notify_console(search_name, listing):
    price = f"${listing['price']}" if listing.get("price") is not None else "price n/a"
    print(f"[ALERT] '{search_name}' matched: {listing['title']} ({price}) -> {listing['url']}")


def _notify_telegram(search_name, listing):
    price = f"${listing['price']}" if listing.get("price") is not None else "price n/a"
    text = (
        f"🔔 New match for \"{search_name}\"\n"
        f"{listing['title']} — {price}\n"
        f"{listing.get('location') or ''}\n"
        f"{listing['url']}"
    )
    try:
        requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
            data={"chat_id": TELEGRAM_CHAT_ID, "text": text},
            timeout=10,
        )
    except requests.RequestException as e:
        print(f"[notifier] Telegram send failed: {e}")
