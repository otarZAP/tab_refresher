TAB REFRESHER — Quick Start
============================

FIRST TIME ONLY
---------------
1. Make sure Python is installed (python.org/downloads — check "Add Python to PATH")
2. Double-click  install.bat   (installs the 2 libraries it needs)

EVERY TIME AFTER
----------------
1. Double-click  START.bat
2. In the app, click  "Launch Browser"  — a new browser window opens
3. In THAT browser window, open the tabs you want to keep refreshed
4. In the app, type site keywords in the box (one per line), like:
       twitch.tv
       streamlabs.com
   (Or leave it empty to refresh ALL open tabs.)
5. Click  ▶ Start

That's it. The app refreshes every matching tab every 5 minutes (or whatever you set).

KEEPING THINGS LOGGED IN ACROSS SESSIONS (one-time setup)
---------------------------------------------------------
The app launches its OWN dedicated browser profile so it doesn't touch your
regular Chrome. To make it remember your logins and reopen your tabs next time:

1. Click  "Launch Browser"  to open the app's dedicated browser window
2. Sign in to Twitch, Streamlabs, etc. — those logins will be remembered forever
3. In the address bar, go to  chrome://settings/onStartup
4. Pick  "Continue where you left off"
5. Open the tabs you want to keep — they'll come back automatically every time

After this, every future session is: double-click START.bat → Launch Browser →
all your tabs reopen, already logged in → click Start. Done.

WHAT THE STATUS BAR MEANS
-------------------------
   Ready                 — launch the browser to begin
   Launching browser…    — waiting for the browser to start up
   Browser ready         — open your tabs, then click Start
   Running               — actively refreshing on the schedule you set
   Browser closed        — the browser window was closed; relaunch to continue

GOTCHAS
-------
- The tabs must be open in the browser window the APP launched.
  Your regular Chrome won't work — it's a security thing, by design.
- If "Launch Browser" doesn't seem to work, close ALL Chrome windows and try
  again. The app's dedicated profile can't share with your normal Chrome.
- The activity log shows recent refreshes (last 500 lines). Older lines drop off.
- If a tab fails with "timeout", that tab is hung in Chrome — reload it manually.
