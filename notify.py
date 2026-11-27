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
            "Priority": "4",
        },
        timeout=10,
    )
    response.raise_for_status()


def main():
    previously_available = False

    while True:
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        retry_after = 300
        try:
            available, _, retry_after = check_tickets()
            print(retry_after)
            # available = True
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
            if error.response is not None and error.response.status_code == 429:
                retry_after = error.response.headers.get("Retry-After")
            print(f"⚠️ Netzwerkfehler: {error}")
            print(f"⚠️ Rate Limit! Warte {retry_after} Sekunden.")
        except RuntimeError as error:
            print(f"⚠️ Benachrichtigung fehlgeschlagen: {error}")

        if retry_after:
            time.sleep(retry_after)
            print(f"sleep {retry_after} seconds")
        else:
            time.sleep(random.randint(0, CHECK_INTERVAL))


if __name__ == "__main__":
    main()
