"""
splash.py — introductory splash screen shown on launch.
Auto-dismisses after 20 seconds; user can skip immediately.

Caesar Cipher — Version 5.0
"""
import tkinter as tk

from constants import (BG, CARD, DIVIDER, TEXT_LT, TEXT_DIM,
                       HDR_TOP, HDR_BOT, BTN_SEC, BTN_EXT)
from widgets import GlossyButton, _adjust
from help_window import show_help


VERSION       = "5.0"
SPLASH_DELAY  = 10_000   # ms before auto-dismiss


def show_entry_dialogue(root):
    """
    Display the splash screen.
    Auto-dismisses after SPLASH_DELAY ms or immediately when Skip is clicked.
    Returns 'open' normally, or 'exit' if the window is closed via the X button.
    """
    chosen = tk.StringVar(value="")

    splash = tk.Toplevel(root)
    splash.title("Caesar Cipher")
    splash.configure(bg=BG)
    splash.resizable(False, False)
    splash.grab_set()
    splash.focus_force()

    sw, sh = 440, 520
    splash.update_idletasks()
    sx = (splash.winfo_screenwidth()  - sw) // 2
    sy = (splash.winfo_screenheight() - sh) // 2
    splash.geometry(f"{sw}x{sh}+{sx}+{sy}")

    # ── Version label ─────────────────────────────────────────────────────────
    lbl = tk.Label(splash, text=f"v{VERSION}",
                   bg=BG, fg=TEXT_DIM, font=("Segoe UI", 8))
    splash.after(60, lambda: lbl.place(x=sw - 6, y=sh - 6, anchor="se"))

    # ── Close / skip helpers ──────────────────────────────────────────────────
    _auto_id = [None]

    def dismiss(result="open"):
        if _auto_id[0]:
            splash.after_cancel(_auto_id[0])
        chosen.set(result)
        splash.destroy()

    def on_close():
        dismiss("exit")

    splash.protocol("WM_DELETE_WINDOW", on_close)

    # Schedule auto-dismiss
    _auto_id[0] = splash.after(SPLASH_DELAY, dismiss)

    # ── Glossy header ─────────────────────────────────────────────────────────
    hc = tk.Canvas(splash, height=80, bg=BG, highlightthickness=0)
    hc.pack(fill="x")

    def draw_header(e=None):
        hc.delete("all")
        cw = hc.winfo_width() or sw
        hc.create_rectangle(0,  0, cw, 40, fill=HDR_TOP, outline="")
        hc.create_rectangle(0, 40, cw, 80, fill=HDR_BOT, outline="")
        hc.create_line(0, 40, cw, 40, fill=_adjust(HDR_TOP, +30), width=1)
        hc.create_text(cw // 2, 24, text="CAESAR CIPHER",
                       fill="white", font=("Segoe UI", 20, "bold"), anchor="center")
        hc.create_text(cw // 2, 60, text="encrypt  ·  send  ·  decrypt",
                       fill=_adjust(HDR_TOP, +60), font=("Segoe UI", 9, "italic"),
                       anchor="center")

    hc.bind("<Configure>", draw_header)
    splash.after(50, draw_header)

    # ── Lock icon ─────────────────────────────────────────────────────────────
    tk.Label(splash, text="🔐",
             bg=BG, font=("Segoe UI", 52)).pack(pady=(28, 0))

    # ── Title / tagline ───────────────────────────────────────────────────────
    tk.Label(splash, text="Welcome to Caesar Cipher",
             bg=BG, fg=TEXT_LT,
             font=("Segoe UI", 15, "bold")).pack(pady=(14, 4))

    tk.Label(splash,
             text="Type or import a message, set a Caesar Shift,\n"
                  "then click Encrypt or Decrypt.",
             bg=BG, fg=TEXT_DIM,
             font=("Segoe UI", 10),
             justify="center").pack(pady=(0, 6))

    # ── Help hint ─────────────────────────────────────────────────────────────
    hint_frame = tk.Frame(splash, bg=CARD,
                          highlightbackground=DIVIDER, highlightthickness=1)
    hint_frame.pack(padx=40, pady=(10, 0), fill="x")

    tk.Label(hint_frame,
             text="❓  New here? Click the  ?  Help  button\n"
                  "in the app to learn how everything works.",
             bg=CARD, fg=TEXT_LT,
             font=("Segoe UI", 10),
             justify="center").pack(padx=16, pady=12)

    # ── Skip button ───────────────────────────────────────────────────────────
    GlossyButton(splash, text="▶  Get Started",
                 command=dismiss,
                 base_color=BTN_SEC, width=140, height=34,
                 font=("Segoe UI", 10, "bold")).pack(pady=(24, 0))

    root.wait_window(splash)
    return chosen.get()
