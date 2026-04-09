import json
import os
import urllib.parse
import urllib.request


def send_telegram_notification(message, chat_id=None):
    """Token va chat id bo'lsa Telegramga xabar yuboradi, bo'lmasa jim o'tkazib yuboradi."""
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    target_chat_id = chat_id or os.getenv('TELEGRAM_CHAT_ID')
    if not token or not target_chat_id:
        return False

    url = f'https://api.telegram.org/bot{token}/sendMessage'
    payload = urllib.parse.urlencode({'chat_id': target_chat_id, 'text': message}).encode()

    try:
        request = urllib.request.Request(url, data=payload)
        with urllib.request.urlopen(request, timeout=5) as response:
            return json.loads(response.read().decode()).get('ok', False)
    except Exception:
        return False
