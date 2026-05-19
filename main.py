"""Tab Refresher — small Tkinter GUI that keeps a list of Chrome tabs refreshed."""

import asyncio
import os
import subprocess
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox

import config_manager
import refresher

_LOCALAPPDATA = os.environ.get("LOCALAPPDATA", "")
BROWSER_PATHS = {
    "Chrome": [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.join(_LOCALAPPDATA, r"Google\Chrome\Application\chrome.exe"),
    ],
    "Edge": [
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        os.path.join(_LOCALAPPDATA, r"Microsoft\Edge\Application\msedge.exe"),
    ],
}
BROWSER_CHOICES = ("Auto", "Chrome", "Edge")
CHROME_PROFILE_DIR = os.path.join(os.path.expanduser("~"), "chrome-refresher-profile")
LOG_MAX_LINES = 500

STATUS_STYLES = {
    "idle":          ("● Ready — click Launch Browser to begin",              "#888888"),
    "launching":     ("● Launching browser…",                                 "#1f6feb"),
    "browser_ready": ("● Browser ready — open your tabs, then click Start",   "#1f6feb"),
    "running":       ("● Running — refreshing on schedule",                   "#2ea043"),
    "disconnected":  ("⚠ Browser closed — click Launch Browser to reconnect", "#d1242f"),
}


def find_browser(choice):
    """Return path to browser exe based on user choice, or None if not found."""
    if choice == "Auto":
        order = ["Chrome", "Edge"]
    else:
        order = [choice]
    for name in order:
        for path in BROWSER_PATHS.get(name, []):
            if path and os.path.exists(path):
                return path
    return None


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Tab Refresher")
        self.geometry("560x620")
        self.minsize(460, 480)

        self.cfg = config_manager.load()
        self.running = False
        self.stop_event = threading.Event()
        self.status = "idle"

        self._build_ui()
        # Pick up an already-launched browser from a previous app session.
        if refresher.is_chrome_running():
            self._set_status("browser_ready")
            self._log("Found existing browser session. Ready to Start.")
        else:
            self._set_status("idle")
            self._log("Ready. 1) Click Launch Browser  2) Open your tabs  3) Hit Start.")

    def _build_ui(self):
        self.status_var = tk.StringVar(value="")
        self.status_label = tk.Label(
            self, textvariable=self.status_var, anchor="w",
            font=("Segoe UI", 10, "bold"),
        )
        self.status_label.pack(fill="x", padx=10, pady=(10, 0))

        row1 = ttk.Frame(self)
        row1.pack(fill="x", padx=10, pady=10)
        ttk.Button(row1, text="Launch Browser", command=self.launch_chrome).pack(side="left")
        ttk.Label(row1, text="Browser").pack(side="left", padx=(12, 4))
        self.browser_var = tk.StringVar(value=self.cfg.get("browser", "Auto"))
        ttk.Combobox(
            row1, textvariable=self.browser_var,
            values=BROWSER_CHOICES, state="readonly", width=8,
        ).pack(side="left")
        ttk.Label(row1, text="Every").pack(side="left", padx=(12, 4))
        self.interval_var = tk.StringVar(value=str(self.cfg["interval_minutes"]))
        ttk.Entry(row1, textvariable=self.interval_var, width=4).pack(side="left")
        ttk.Label(row1, text="min").pack(side="left", padx=(2, 0))

        ttk.Label(
            self,
            text=(
                "Filter (optional) — one keyword per line. Only tabs whose URL "
                "contains a keyword get refreshed.\nLeave EMPTY to refresh ALL "
                "open tabs in the launched browser window."
            ),
            justify="left",
        ).pack(anchor="w", padx=10)
        self.tabs_text = tk.Text(self, height=6, wrap="word")
        self.tabs_text.pack(fill="x", padx=10)
        self.tabs_text.insert("1.0", "\n".join(self.cfg["tabs"]))

        row2 = ttk.Frame(self)
        row2.pack(fill="x", padx=10, pady=10)
        self.start_btn = ttk.Button(row2, text="▶ Start", command=self.toggle)
        self.start_btn.pack(side="left")
        ttk.Button(row2, text="Refresh now", command=self.refresh_once).pack(side="left", padx=8)
        ttk.Button(row2, text="Save settings", command=self.save_settings).pack(side="right")

        ttk.Label(self, text="Activity log:").pack(anchor="w", padx=10)
        self.log = tk.Text(self, height=14, state="disabled", bg="#1e1e1e", fg="#cccccc")
        self.log.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _set_status(self, state):
        text, color = STATUS_STYLES[state]
        self.status = state
        def apply():
            self.status_var.set(text)
            self.status_label.config(fg=color)
        self.after(0, apply)

    def _log(self, msg):
        ts = time.strftime("%H:%M:%S")
        def append():
            self.log.config(state="normal")
            self.log.insert("end", f"[{ts}] {msg}\n")
            line_count = int(self.log.index("end-1c").split(".")[0])
            if line_count > LOG_MAX_LINES:
                self.log.delete("1.0", f"{line_count - LOG_MAX_LINES + 1}.0")
            self.log.see("end")
            self.log.config(state="disabled")
        self.after(0, append)

    def _keywords(self):
        raw = self.tabs_text.get("1.0", "end").strip()
        return [line.strip() for line in raw.splitlines() if line.strip()]

    def _interval(self):
        try:
            return max(0.1, float(self.interval_var.get()))
        except ValueError:
            return 5.0

    def save_settings(self):
        self.cfg["interval_minutes"] = self._interval()
        self.cfg["tabs"] = self._keywords()
        self.cfg["browser"] = self.browser_var.get()
        config_manager.save(self.cfg)
        self._log("Settings saved.")

    def launch_chrome(self):
        if refresher.is_chrome_running():
            self._log("Browser debug session already running on port 9222.")
            self._set_status("browser_ready")
            return
        choice = self.browser_var.get()
        browser = find_browser(choice)
        if not browser:
            messagebox.showerror(
                "Browser not found",
                f"Couldn't find {choice}. Install Chrome (google.com/chrome) "
                "or Edge, or change the Browser dropdown.",
            )
            return
        os.makedirs(CHROME_PROFILE_DIR, exist_ok=True)
        try:
            subprocess.Popen([
                browser,
                f"--remote-debugging-port={refresher.CDP_PORT}",
                f"--user-data-dir={CHROME_PROFILE_DIR}",
            ])
        except OSError as e:
            messagebox.showerror("Couldn't launch browser", str(e))
            return
        self._set_status("launching")
        self._log(f"Launching {os.path.basename(browser)}…")
        threading.Thread(target=self._wait_for_browser, daemon=True).start()

    def _wait_for_browser(self):
        # Chrome opens the debug port early in startup. Poll up to 10s so Start
        # works the moment it's ready and we don't report a false failure.
        for _ in range(20):
            if refresher.is_chrome_running():
                self._set_status("browser_ready")
                self._log("Browser ready. Open your tabs in THIS window, then click Start.")
                return
            time.sleep(0.5)
        self._set_status("idle")
        self._log("Browser didn't open the debug port within 10 seconds.")
        self.after(0, lambda: messagebox.showwarning(
            "Browser didn't start",
            "The launched browser didn't open its debug port within 10 seconds.\n\n"
            "Most common cause: another Chrome window is already using this "
            "tool's profile.\n\nClose all Chrome windows, then click Launch "
            "Browser again.",
        ))

    def refresh_once(self):
        threading.Thread(
            target=self._do_refresh, args=(self._keywords(), False), daemon=True,
        ).start()

    def _do_refresh(self, keywords, in_loop):
        if not refresher.is_chrome_running():
            if in_loop:
                self.after(0, self._handle_disconnect)
            else:
                self._log("Browser isn't running with debug port — click Launch Browser first.")
            return
        try:
            results = asyncio.run(refresher.refresh_all(keywords))
        except Exception as e:
            self._log(f"Error: {e}")
            return
        if not results:
            if keywords:
                self._log(f"No open tabs matched: {', '.join(keywords)}")
            else:
                self._log("No open tabs to refresh.")
            return
        for url, err in results:
            if err:
                self._log(f"FAILED  {url}  ({err})")
            else:
                self._log(f"Refreshed  {url}")

    def _handle_disconnect(self):
        if self.status == "disconnected":
            return
        self.stop_event.set()
        self.running = False
        self.start_btn.config(text="▶ Start")
        self._set_status("disconnected")
        self._log("Browser closed mid-session. Refresh loop stopped.")
        messagebox.showwarning(
            "Browser closed",
            "The browser window was closed during the refresh loop.\n\n"
            "Click Launch Browser to reconnect, then Start again.",
        )

    def toggle(self):
        if self.running:
            self.stop_event.set()
            self.running = False
            self.start_btn.config(text="▶ Start")
            if refresher.is_chrome_running():
                self._set_status("browser_ready")
            self._log("Stopped.")
        else:
            if not refresher.is_chrome_running():
                messagebox.showinfo(
                    "Launch the browser first",
                    "Click Launch Browser, wait for it to open, then click Start.",
                )
                return
            self.save_settings()
            self.stop_event.clear()
            self.running = True
            self.start_btn.config(text="■ Stop")
            self._set_status("running")
            threading.Thread(target=self._loop, daemon=True).start()
            self._log(f"Started — refreshing every {self._interval()} min.")

    def _loop(self):
        while not self.stop_event.is_set():
            self._do_refresh(self._keywords(), in_loop=True)
            interval_sec = self._interval() * 60
            if self.stop_event.wait(timeout=interval_sec):
                return

    def _on_close(self):
        if self.running:
            if not messagebox.askyesno(
                "Refresher is running",
                "The refresher is still running. Stop it and close?",
            ):
                return
        self.stop_event.set()
        self.destroy()


if __name__ == "__main__":
    App().mainloop()
