"""Shared configuration and ticket availability check."""

import requests
from bs4 import BeautifulSoup

URL = "https://tickets.events.ccc.de/40c3/secondhand/"
HEADERS = {"User-Agent": "Mozilla/5.0 (ticket-checker; +https://example.com)"}
NO_TICKETS_TEXT = "no tickets available at the moment. check back later!"
CHECK_INTERVAL = 120


def check_tickets():
    """Fetch the marketplace and return whether tickets may be available and its HTML."""
    response = requests.get(URL, headers=HEADERS, timeout=10)
    retry_after = response.headers.get("Retry-After")
    print(retry_after)
    # response.raise_for_status()

    page_text = BeautifulSoup(response.text, "html.parser").get_text().lower()
    return NO_TICKETS_TEXT not in page_text, response.text, retry_after
