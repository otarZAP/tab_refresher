"""Talks to Chrome via the DevTools Protocol on localhost:9222.

Chrome exposes a tiny HTTP API when launched with --remote-debugging-port.
We list tabs over HTTP, then send a Page.reload command over each tab's WebSocket.
No focus stealing, no driver, no Selenium.
"""

import asyncio
import json

import requests
import websockets

CDP_PORT = 9222
BASE_URL = f"http://localhost:{CDP_PORT}"


def is_chrome_running():
    try:
        requests.get(f"{BASE_URL}/json/version", timeout=1)
        return True
    except requests.RequestException:
        return False


def list_tabs():
    try:
        return requests.get(f"{BASE_URL}/json", timeout=2).json()
    except (requests.RequestException, ValueError):
        return []


def find_matching_tabs(keywords):
    """Return tabs to refresh. Empty keywords = ALL open page tabs."""
    needles = [k.strip().lower() for k in keywords if k.strip()]
    matches = []
    for tab in list_tabs():
        if tab.get("type") != "page":
            continue
        url = tab.get("url", "").lower()
        if not needles or any(n in url for n in needles):
            matches.append(tab)
    return matches


async def _reload(ws_url):
    async with websockets.connect(ws_url, max_size=None, open_timeout=5) as ws:
        await ws.send(json.dumps({"id": 1, "method": "Page.reload"}))
        await ws.recv()


async def refresh_all(keywords):
    """Refresh every tab whose URL contains one of the keywords.

    Returns a list of (url, error_or_None) tuples for the caller to log.
    """
    results = []
    for tab in find_matching_tabs(keywords):
        url = tab.get("url", "?")
        try:
            # Cap each reload so one hung tab can't freeze a multi-hour stream session.
            await asyncio.wait_for(_reload(tab["webSocketDebuggerUrl"]), timeout=10)
            results.append((url, None))
        except asyncio.TimeoutError:
            results.append((url, "timeout"))
        except Exception as e:
            results.append((url, str(e)))
    return results
