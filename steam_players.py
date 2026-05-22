import tkinter as tk
from tkinter import ttk
import urllib.request
import json
import threading


BG_DARK      = "#0f1923"
BG_CARD      = "#1a2634"
BG_ENTRY     = "#243447"
ACCENT_BLUE  = "#1b9cfc"
ACCENT_TEAL  = "#1de9b6"
TEXT_PRIMARY = "#e8edf3"
TEXT_MUTED   = "#7a8fa6"
TEXT_ERROR   = "#ff6b6b"
BORDER       = "#2e4057"

SEARCH_URL   = "https://store.steampowered.com/api/storesearch/?term={}&l=english&cc=US"
PLAYERS_URL  = "https://api.steampowered.com/ISteamUserStats/GetNumberOfCurrentPlayers/v1/?appid={}"


def search_game(name: str):
    url = SEARCH_URL.format(urllib.parse.quote(name))
    with urllib.request.urlopen(url, timeout=8) as r:
        data = json.loads(r.read())
    items = data.get("items", [])
    if not items:
        return None, None
    top = items[0]
    return top["id"], top["name"]


def get_players(appid: int):
    url = PLAYERS_URL.format(appid)
    with urllib.request.urlopen(url, timeout=8) as r:
        data = json.loads(r.read())
    result = data.get("response", {})
    if result.get("result") != 1:
        return None
    return result["player_count"]


import urllib.parse


class SteamApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Steam Online Players")
        self.resizable(False, False)
        self.configure(bg=BG_DARK)

        self._build_ui()
        self._center()

    def _center(self):
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

    def _build_ui(self):
        outer = tk.Frame(self, bg=BG_DARK, padx=32, pady=32)
        outer.pack()

        tk.Label(
            outer, text="🎮  Steam Live Players",
            font=("Segoe UI", 20, "bold"),
            bg=BG_DARK, fg=ACCENT_BLUE
        ).pack(anchor="w")

        tk.Label(
            outer, text="Hozirgi onlayn o'yinchilar sonini tekshiring",
            font=("Segoe UI", 10),
            bg=BG_DARK, fg=TEXT_MUTED
        ).pack(anchor="w", pady=(2, 20))

        card = tk.Frame(outer, bg=BG_CARD,
                        highlightbackground=BORDER,
                        highlightthickness=1)
        card.pack(fill="x", padx=0, pady=0, ipadx=20, ipady=20)

        tk.Label(card, text="O'yin nomi",
                 font=("Segoe UI", 10, "bold"),
                 bg=BG_CARD, fg=TEXT_MUTED).pack(anchor="w", padx=20, pady=(20, 4))

        entry_frame = tk.Frame(card, bg=BG_ENTRY,
                               highlightbackground=ACCENT_BLUE,
                               highlightthickness=0)
        entry_frame.pack(fill="x", padx=20)

        self.entry = tk.Entry(
            entry_frame, font=("Segoe UI", 13),
            bg=BG_ENTRY, fg=TEXT_PRIMARY,
            insertbackground=ACCENT_BLUE,
            relief="flat", bd=0,
            width=36
        )
        self.entry.pack(side="left", fill="x", expand=True,
                        ipady=10, padx=(12, 0))
        self.entry.insert(0, "Counter-Strike 2")

        self.entry.bind("<FocusIn>",
            lambda e: entry_frame.configure(highlightthickness=2))
        self.entry.bind("<FocusOut>",
            lambda e: entry_frame.configure(highlightthickness=0))
        self.entry.bind("<Return>", lambda e: self._start_search())

        tk.Frame(card, bg=BORDER, height=1).pack(fill="x", padx=20, pady=12)

        self.btn = tk.Button(
            card, text="Qidirish  →",
            font=("Segoe UI", 12, "bold"),
            bg=ACCENT_BLUE, fg="#ffffff",
            activebackground="#1480d8", activeforeground="#ffffff",
            relief="flat", bd=0,
            cursor="hand2", padx=20, pady=10,
            command=self._start_search
        )
        self.btn.pack(padx=20, pady=(0, 20), fill="x")

        self.result_frame = tk.Frame(outer, bg=BG_DARK)
        self.result_frame.pack(fill="x", pady=(20, 0))

        self.status_lbl = tk.Label(
            self.result_frame, text="",
            font=("Segoe UI", 11),
            bg=BG_DARK, fg=TEXT_MUTED,
            justify="center"
        )
        self.status_lbl.pack()

        self.game_name_lbl = tk.Label(
            self.result_frame, text="",
            font=("Segoe UI", 13, "bold"),
            bg=BG_DARK, fg=TEXT_PRIMARY,
            justify="center"
        )
        self.game_name_lbl.pack()

        self.players_lbl = tk.Label(
            self.result_frame, text="",
            font=("Segoe UI", 34, "bold"),
            bg=BG_DARK, fg=ACCENT_TEAL,
            justify="center"
        )
        self.players_lbl.pack()

        self.sub_lbl = tk.Label(
            self.result_frame, text="",
            font=("Segoe UI", 10),
            bg=BG_DARK, fg=TEXT_MUTED
        )
        self.sub_lbl.pack(pady=(0, 8))

        self.progress = ttk.Progressbar(
            self.result_frame, mode="indeterminate", length=340
        )
        style = ttk.Style()
        style.theme_use("default")
        style.configure("TProgressbar",
                         troughcolor=BG_CARD,
                         background=ACCENT_BLUE,
                         thickness=3)

    def _set_status(self, msg, color=TEXT_MUTED):
        self.status_lbl.configure(text=msg, fg=color)

    def _clear_result(self):
        self.game_name_lbl.configure(text="")
        self.players_lbl.configure(text="")
        self.sub_lbl.configure(text="")

    def _start_search(self):
        name = self.entry.get().strip()
        if not name:
            self._set_status("⚠  O'yin nomini kiriting!", TEXT_ERROR)
            return
        self.btn.configure(state="disabled", text="Yuklanmoqda…")
        self._clear_result()
        self._set_status("Steam'dan qidirilmoqda…")
        self.progress.pack(pady=(4, 0))
        self.progress.start(10)
        threading.Thread(target=self._fetch, args=(name,), daemon=True).start()

    def _fetch(self, name):
        try:
            appid, game_name = search_game(name)
            if appid is None:
                self.after(0, self._show_error, "O'yin topilmadi 😕")
                return
            players = get_players(appid)
            if players is None:
                self.after(0, self._show_error,
                           f"'{game_name}' uchun ma'lumot yo'q")
                return
            self.after(0, self._show_result, game_name, players, appid)
        except Exception as ex:
            self.after(0, self._show_error, f"Xato: {ex}")

    def _show_result(self, game_name, players, appid):
        self.progress.stop()
        self.progress.pack_forget()
        self.btn.configure(state="normal", text="Qidirish  →")

        self._set_status("✅  Ma'lumot muvaffaqiyatli olindi", "#4cde8f")
        self.game_name_lbl.configure(
            text=f"🎮  {game_name}   (AppID: {appid})")
        self.players_lbl.configure(
            text=f"{players:,}".replace(",", " "))
        self.sub_lbl.configure(text="onlayn o'yinchi hozir")

    def _show_error(self, msg):
        self.progress.stop()
        self.progress.pack_forget()
        self.btn.configure(state="normal", text="Qidirish  →")
        self._set_status(f"❌  {msg}", TEXT_ERROR)


if __name__ == "__main__":
    app = SteamApp()
    app.mainloop()
