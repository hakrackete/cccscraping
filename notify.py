"""Check the marketplace in the background and send notifications via ntfy.sh."""

import os
import random
import time
from datetime import datetime
from urllib.parse import quote

import requests

from ticket_checker import CHECK_INTERVAL, URL, check_tickets

# NTFY_TOPIC = os.environ.get("NTFY_TOPIC")
NTFY_TOPIC = "ccc-marketplace"


def send_notification():
    if not NTFY_TOPIC:
        raise RuntimeError(
            "Bitte vor dem Start die Umgebungsvariable NTFY_TOPIC setzen."
        )

    topic_url = f"https://ntfy.sh/{quote(NTFY_TOPIC, safe='')}"
    msg = f"Tickets available: {URL}"
    response = requests.post(
        topic_url,
        data=msg.encode("utf-8"),
        headers={
            "Title": "Tickets available",
            "Click": URL,
        },
        timeout=10,
    )
    response.raise_for_status()


def main():
    previously_available = False

    while True:
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        try:
            available, _ = check_tickets()
            if available:
                print(f"JETZT {URL} at {timestamp}")
                if not previously_available:
                    send_notification()
                    print("📨 ntfy-Benachrichtigung gesendet")
                previously_available = True
            else:
                print(f"nicht {URL} at {timestamp}")
                print("❌ Keine Tickets verfügbar")
                previously_available = False
        except requests.RequestException as error:
            print(f"⚠️ Netzwerkfehler: {error}")
        except RuntimeError as error:
            print(f"⚠️ Benachrichtigung fehlgeschlagen: {error}")

        time.sleep(random.randint(0, CHECK_INTERVAL))


if __name__ == "__main__":
    main()
