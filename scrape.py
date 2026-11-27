"""Check the marketplace and alert locally with a sound and Firefox."""

import random
import subprocess
import time
from datetime import datetime

import requests

from ticket_checker import CHECK_INTERVAL, URL, check_tickets


# on other OS-es, try a terminal based soundplayer - change path to the Soundfile
def beep():
    subprocess.Popen(["paplay", "/usr/share/sounds/freedesktop/stereo/complete.oga"])


def main():
    while True:
        try:
            available, html, _  = check_tickets()
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            if available:
                print(f"JETZT {URL} at {timestamp}")
                try:
                    beep()
                except OSError as error:
                    print(f"⚠️ Piepton konnte nicht abgespielt werden: {error}")
                try:
                    subprocess.Popen(["firefox", "--new-window", URL])
                except OSError as error:
                    print(f"⚠️ Firefox konnte nicht gestartet werden: {error}")
                filename = f"responses/secondhand_{timestamp}.html"
                with open(filename, "w", encoding="utf-8") as f:
                    f.write(html)
                print("🎉 TICKETS MÖGLICHERWEISE VERFÜGBAR!")
            else:
                print(f"nicht {URL} at {timestamp}")
                print("❌ Keine Tickets verfügbar")

        except requests.RequestException as error:
            print(f"⚠️ Fehler beim Abrufen: {error}")
        except OSError as error:
            print(f"⚠️ Datei konnte nicht gespeichert werden: {error}")

        time.sleep(random.randint(0, CHECK_INTERVAL))


if __name__ == "__main__":
    main()
