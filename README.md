# Tab Refresher

A tiny Windows app that keeps a list of browser tabs auto-refreshed on a schedule. Built for **streamers** who run monitoring dashboards (Streamlabs, Twitch dashboard, follower counters, chat tools, donation alerts) and need them to stay fresh during multi-hour streams without manual reloads.

No browser extension. No Selenium. No focus stealing. Just a small GUI that talks to Chrome's built-in DevTools Protocol.

---

## Why this exists

Streaming dashboards go stale. Auth expires, websockets disconnect, "load more" feeds freeze. Mid-stream is the worst time to notice. Browser extensions can do timed reloads, but most streamers want a glance-at-it tray window with a clear status, not yet another extension cluttering their main browser.

This is that.

---

## What it does

- Launches a dedicated Chrome (or Edge) window with its own profile — your normal browser is untouched.
- You open whatever tabs you want refreshed in that window.
- Picks any/all of those tabs by URL keyword and reloads them on a schedule (1 minute to whatever).
- Shows a big visible status: **Ready / Browser ready / Running / Browser closed**.
- Remembers your settings between runs. Remembers logins in the dedicated profile.

## What it does NOT do

- Doesn't touch your regular Chrome or its tabs.
- Doesn't bypass logins, paywalls, or rate limits — `Page.reload` is the same as pressing F5.
- Doesn't preserve scroll position or in-page state across reloads (Chrome doesn't either).
- Doesn't auto-restart Chrome if it crashes — it alerts you instead.

---

## Quick Start

**Requires:** Windows + Python 3.9+ ([download](https://www.python.org/downloads/) — check "Add Python to PATH" during install).

```
1. Double-click install.bat   (one time — installs the 2 dependencies)
2. Double-click START.bat
3. Click "Launch Browser" in the app
4. Sign in to your dashboards in the launched window (one time)
5. Open the tabs you want refreshed
6. Click ▶ Start
```

## Making it persistent across sessions

The launched browser uses a dedicated profile at `%USERPROFILE%\chrome-refresher-profile`. To make tabs and logins persist between sessions:

1. Click **Launch Browser**.
2. Sign in to Twitch / Streamlabs / etc. in that window — these logins are saved there forever.
3. Visit `chrome://settings/onStartup` in that window.
4. Pick **Continue where you left off**.
5. Open your dashboard tabs.

From then on, every time you double-click `START.bat`, the same browser opens with the same tabs, already signed in. Click Start and walk away.

---

## How it works

1. The app launches `chrome.exe` (or `msedge.exe`) with `--remote-debugging-port=9222` and a dedicated `--user-data-dir`.
2. Chrome exposes its DevTools Protocol over HTTP+WebSocket on port 9222.
3. The app lists open tabs via `GET /json`, filters by URL keyword, and sends `Page.reload` over each tab's WebSocket.
4. No extension, no Selenium, no automated input.

The whole reloader is about 70 lines (`refresher.py`).

---

## Files

| File | What |
|---|---|
| `main.py` | Tkinter GUI |
| `refresher.py` | DevTools Protocol client (HTTP + WebSocket) |
| `config_manager.py` | Loads/saves `config.json` |
| `START.bat` | Double-click launcher (runs `pythonw main.py`) |
| `install.bat` | One-time `pip install requests websockets` |

---

## Known limitations

- Windows only as written (the launch paths are hard-coded to common Chrome/Edge install locations on Windows). Cross-platform would be a small change.
- Per-tab reload is sequential, not parallel. For 5–10 tabs at multi-minute intervals this doesn't matter; for 50 tabs at 30-second intervals it would.
- If Chrome crashes mid-session, the app surfaces a dialog and stops — it doesn't auto-relaunch. By design: an unattended relaunch during a live stream feels worse than a clear alert.

## Roadmap / Ideas

This started as a single-purpose tool for one streamer. Possible directions if there's interest:

- Auto-detect when a dashboard has actually died vs. is just stale (HTTP probes, content hashing).
- Per-tab refresh intervals instead of one global interval.
- OBS WebSocket integration: trigger a scene change or audio cue when something breaks.
- Cross-platform (macOS / Linux).
- Modern UI (Tkinter is functional but dated).

If you'd find any of these useful, open an issue.

---

## License

MIT — do whatever you want with it. No warranty.
