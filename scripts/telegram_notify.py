"""Send one Telegram message from a GitHub Actions script (standard library
only). Reads TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID."""
import os
import urllib.parse
import urllib.request


def send_telegram(message):
    """Raises RuntimeError when the message was not sent, so the caller can
    fail its run: GitHub's failure email then replaces the lost message."""
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        raise RuntimeError("TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID not configured")
    data = urllib.parse.urlencode(
        {"chat_id": chat, "text": message, "disable_web_page_preview": "true"}
    ).encode()
    try:
        with urllib.request.urlopen(
            f"https://api.telegram.org/bot{token}/sendMessage", data=data, timeout=30
        ) as response:
            response.read()
    except Exception as exc:
        # The class only: the URL holds the bot token.
        raise RuntimeError(f"Telegram send failed ({type(exc).__name__})") from None
