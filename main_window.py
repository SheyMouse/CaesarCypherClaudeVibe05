"""
main_window.py — main application window.

Caesar Cipher — Version 5.0
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import random
import os

try:
    import pyperclip
    PYPERCLIP = True
except ImportError:
    PYPERCLIP = False

from constants import (BG, CARD, DIVIDER, TEXT_LT, TEXT_DIM,
                       HDR_TOP, HDR_BOT, ACCENT_LT,
                       BTN_ENC, BTN_DEC, BTN_SEC, BTN_CLR, BTN_EXT, BTN_RND,
                       FONT_TXT, FONT_BTN, FONT_BTNL,
                       CHAR_LIMIT, WARN_AT, SHIFT_MIN, SHIFT_MAX)
from cipher import caesar_cipher
from widgets import GlossyButton, _adjust, show_toast
from help_window import show_help

LOG_FILE      = "testing.txt"
CODEBOOK_1    = "Z3R0C00L!1"
CODEBOOK_2    = "X9W!LDK3y@"


# ── Test logger ───────────────────────────────────────────────────────────────
def _write_log(action, shift1, shift2, original, result):
    """Prepend a timestamped entry to testing.txt."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = (
        f"{'='*60}\n"
        f"  {action.upper()}  —  {timestamp}\n"
        f"{'='*60}\n"
        f"  Shift 1  : {shift1}\n"
        f"  Shift 2  : {shift2}\n"
        f"  Original : {original}\n"
        f"  Result   : {result}\n\n"
    )
    existing = ""
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, encoding="utf-8") as f:
                existing = f.read()
        except OSError:
            pass
    try:
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            f.write(entry + existing)
    except OSError:
        pass


class MainWindow:
    """Encapsulates the entire main application window."""

    def __init__(self, root, start_mode):
        self.root         = root
        self._undo_stack  = []
        self._last_shift2 = None

        self._build_styles()
        self._build_header()
        self._build_toolbar()
        self._build_body()
        self._build_footer()

        root.after(100, lambda: self.text_panel.focus_set())

    # ══════════════════════════════════════════════════════════════════════════
    #  STYLES
    # ══════════════════════════════════════════════════════════════════════════
    def _build_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dark.TSpinbox",
                        fieldbackground=CARD, background=CARD,
                        foreground="#ffffff", insertcolor=TEXT_LT,
                        relief="flat", font=("Segoe UI", 17, "bold"),
                        arrowcolor="#ffffff", arrowsize=20,
                        borderwidth=0, padding=4)
        style.map("Dark.TSpinbox", fieldbackground=[("readonly", CARD)])
        style.configure("Auto.Vertical.TScrollbar",
                        troughcolor=CARD, background=DIVIDER,
                        borderwidth=0, arrowsize=0, relief="flat")
        style.map("Auto.Vertical.TScrollbar",
                  background=[("active", TEXT_DIM), ("!active", DIVIDER)])

    # ══════════════════════════════════════════════════════════════════════════
    #  HEADER
    # ══════════════════════════════════════════════════════════════════════════
    def _build_header(self):
        self._hdr = tk.Canvas(self.root, height=68, bg=BG, highlightthickness=0)
        self._hdr.pack(fill="x")
        self._hdr.bind("<Configure>", self._draw_header)
        self.root.after(50, self._draw_header)

    def _draw_header(self, e=None):
        c  = self._hdr
        cw = c.winfo_width() or 560
        c.delete("all")
        c.create_rectangle(0,  0, cw, 34, fill=HDR_TOP, outline="")
        c.create_rectangle(0, 34, cw, 68, fill=HDR_BOT, outline="")
        c.create_line(0, 34, cw, 34, fill=_adjust(HDR_TOP, +30), width=1)
        c.create_text(cw//2, 17, text="CAESAR CIPHER",
                      fill="white", font=("Segoe UI", 20, "bold"), anchor="center")
        c.create_text(cw//2, 47, text="encrypt  ·  send  ·  decrypt",
                      fill=_adjust(HDR_TOP, +60), font=("Segoe UI", 9, "italic"),
                      anchor="center")

    # ══════════════════════════════════════════════════════════════════════════
    #  TOOLBAR
    # ══════════════════════════════════════════════════════════════════════════
    def _build_toolbar(self):
        bar = tk.Frame(self.root, bg=DIVIDER, pady=10)
        bar.pack(fill="x")
        bar.columnconfigure(0, weight=1)
        bar.columnconfigure(2, weight=1)

        # ── Centre: Encryption Keys group ────────────────────────────────────
        centre = tk.Frame(bar, bg=DIVIDER)
        centre.grid(row=0, column=1)

        group = tk.LabelFrame(centre, text="  Encryption Keys  ",
                              bg=DIVIDER, fg=TEXT_LT,
                              font=("Segoe UI", 8, "bold"),
                              bd=1, relief="solid", labelanchor="n")
        group.pack(pady=(0, 4))

        vcmd = (self.root.register(self._validate_shift), "%P")
        sp_kw = dict(width=4, style="Dark.TSpinbox", wrap=True,
                     font=("Segoe UI", 17, "bold"),
                     validate="key", validatecommand=vcmd,
                     from_=SHIFT_MIN, to=SHIFT_MAX)

        # Shift 1
        tk.Label(group, text="SHIFT 1:", bg=DIVIDER, fg="#ffffff",
                 font=("Segoe UI", 12, "bold"), anchor="w"
                 ).grid(row=0, column=0, sticky="w", padx=(12, 6), pady=(8, 3))
        self.shift_var = tk.StringVar(value="0")
        self._spinbox  = ttk.Spinbox(group, textvariable=self.shift_var, **sp_kw)
        self._spinbox.grid(row=0, column=1, padx=(0, 6), pady=(8, 3), ipady=6)
        GlossyButton(group, text="🎲 Random", command=self._random_shift,
                     base_color=BTN_RND, width=100, height=38, font=FONT_BTN
                     ).grid(row=0, column=2, padx=(0, 12), pady=(8, 3))

        # Shift 2
        tk.Label(group, text="SHIFT 2:", bg=DIVIDER, fg="#ffffff",
                 font=("Segoe UI", 12, "bold"), anchor="w"
                 ).grid(row=1, column=0, sticky="w", padx=(12, 6), pady=(3, 10))
        self._shift2_var = tk.StringVar(value="")
        self._spinbox2   = ttk.Spinbox(group, textvariable=self._shift2_var, **sp_kw)
        self._spinbox2.grid(row=1, column=1, padx=(0, 6), pady=(3, 10), ipady=6)
        tk.Label(group, text="(auto-generated on encrypt)",
                 bg=DIVIDER, fg=TEXT_DIM, font=("Segoe UI", 8)
                 ).grid(row=1, column=2, sticky="w", padx=(0, 12), pady=(3, 10))

        tk.Label(centre, text="← Share both numbers with your recipient →",
                 bg=DIVIDER, fg=TEXT_LT, font=("Segoe UI", 10, "bold")).pack()

        # ── Right: utility buttons ────────────────────────────────────────────
        bf = tk.Frame(bar, bg=DIVIDER)
        bf.grid(row=0, column=2, sticky="e", padx=(0, 14))
        for text, cmd, col in (
            ("?  Help",  lambda: show_help(self.root), BTN_SEC),
            ("✕  Clear", self._clear_all,              BTN_CLR),
            ("⏻  Exit",  self.root.destroy,            BTN_EXT),
        ):
            GlossyButton(bf, text=text, command=cmd,
                         base_color=col, width=72, height=30, font=FONT_BTN
                         ).pack(side="left", padx=3)

    # ── Shift helpers ─────────────────────────────────────────────────────────
    def _validate_shift(self, value):
        if value in ("", "-"):
            return True
        try:
            int(value)
            return True
        except ValueError:
            return False

    def _random_shift(self):
        shift = random.choice([s for s in range(SHIFT_MIN, SHIFT_MAX + 1) if s != 0])
        self.shift_var.set(str(shift))
        show_toast(self.root, f"🎲  Shift 1: {shift}")

    def _random_shift2(self):
        """Random non-zero Shift 2, preferring a value different from Shift 1."""
        try:
            shift1 = int(self.shift_var.get())
        except ValueError:
            shift1 = 0
        candidates = [s for s in range(SHIFT_MIN, SHIFT_MAX + 1) if s != 0 and s != shift1]
        return random.choice(candidates) if candidates else random.choice(
            [s for s in range(SHIFT_MIN, SHIFT_MAX + 1) if s != 0])

    def _get_shift(self, label="Shift 1", var=None, action="encrypt"):
        """Validate and return a shift integer from a StringVar, or None on failure."""
        if var is None:
            var = self.shift_var
        try:
            shift = int(var.get())
        except ValueError:
            messagebox.showerror("Invalid Key", f"{label} must be a whole number.")
            return None
        if shift == 0:
            verb = "encrypting" if action == "encrypt" else "decrypting"
            messagebox.showwarning(
                f"No {label} Set",
                f"Please set {label} before {verb}.\n\n"
                f"Choose any value between {SHIFT_MIN} and -1, or 1 and {SHIFT_MAX}."
            )
            return None
        if not (SHIFT_MIN <= shift <= SHIFT_MAX):
            messagebox.showerror(
                f"{label} Out of Range",
                f"{label} must be between {SHIFT_MIN} and {SHIFT_MAX}.\nYou entered: {shift}"
            )
            return None
        return shift

    # ══════════════════════════════════════════════════════════════════════════
    #  BODY
    # ══════════════════════════════════════════════════════════════════════════
    def _build_body(self):
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=24, pady=(12, 4))
        body.columnconfigure(0, weight=1)
        body.rowconfigure(1, weight=1)

        tk.Label(body, text="💬  MESSAGE", bg=BG, fg=TEXT_LT,
                 font=("Segoe UI", 11, "bold")
                 ).grid(row=0, column=0, sticky="w", pady=(0, 4))

        # Text card
        card = tk.Frame(body, bg=CARD, highlightbackground=DIVIDER, highlightthickness=1)
        card.grid(row=1, column=0, sticky="nsew")
        card.rowconfigure(0, weight=1)
        card.columnconfigure(0, weight=1)

        self._scrollbar         = ttk.Scrollbar(card, orient="vertical",
                                                style="Auto.Vertical.TScrollbar")
        self._scrollbar_visible = False

        self.text_panel = tk.Text(card, font=FONT_TXT, bg=CARD, fg=TEXT_LT,
                                  insertbackground=ACCENT_LT, relief="flat", bd=0,
                                  wrap="word", padx=10, pady=8, height=6,
                                  yscrollcommand=self._on_yscroll)
        self.text_panel.grid(row=0, column=0, sticky="nsew")
        self._scrollbar.config(command=self.text_panel.yview)
        self.text_panel.bind("<KeyRelease>", self._on_key)
        self.text_panel.bind("<MouseWheel>",
                             lambda e: self.text_panel.yview_scroll(
                                 int(-1*(e.delta/120)), "units"))

        # Counter
        self._counter_label = tk.Label(body, text=f"0 / {CHAR_LIMIT}",
                                       bg=BG, fg=TEXT_DIM, font=("Segoe UI", 8), anchor="e")
        self._counter_label.grid(row=2, column=0, sticky="ew", pady=(4, 0))

        # Action row
        action_row = tk.Frame(body, bg=BG)
        action_row.grid(row=3, column=0, sticky="ew", pady=(6, 0))
        action_row.columnconfigure(0, weight=1)
        action_row.columnconfigure(1, weight=1)
        GlossyButton(action_row, text="🔒  ENCRYPT →", command=self._do_encrypt,
                     base_color=BTN_ENC, width=150, height=40, font=FONT_BTNL
                     ).grid(row=0, column=0, sticky="ew", padx=(0, 3))
        GlossyButton(action_row, text="← DECRYPT 🔓", command=self._do_decrypt,
                     base_color=BTN_DEC, width=150, height=40, font=FONT_BTNL
                     ).grid(row=0, column=1, sticky="ew", padx=(3, 0))

        # Utility row
        util_row = tk.Frame(body, bg=BG)
        util_row.grid(row=4, column=0, sticky="ew", pady=(4, 0))
        for col, (text, cmd) in enumerate((
            ("💾  Export", self._export_message),
            ("📋  Copy",   self._copy_text),
            ("📄  Paste",  self._paste_text),
            ("📂  Import", self._import_message),
            ("↩  Undo",   self._undo),
        )):
            util_row.columnconfigure(col, weight=1)
            GlossyButton(util_row, text=text, command=cmd,
                         base_color=BTN_SEC, width=84, height=34, font=FONT_BTN
                         ).grid(row=0, column=col, sticky="ew",
                                padx=(0, 3) if col < 4 else (0, 0))

    # ── Scrollbar ─────────────────────────────────────────────────────────────
    def _on_yscroll(self, first, last):
        first, last = float(first), float(last)
        needs = not (first == 0.0 and last == 1.0)
        if needs and not self._scrollbar_visible:
            self._scrollbar.grid(row=0, column=1, sticky="ns")
            self._scrollbar_visible = True
        elif not needs and self._scrollbar_visible:
            self._scrollbar.grid_remove()
            self._scrollbar_visible = False
        self._scrollbar.set(first, last)

    # ══════════════════════════════════════════════════════════════════════════
    #  FOOTER
    # ══════════════════════════════════════════════════════════════════════════
    def _build_footer(self):
        tk.Label(self.root,
                 text="Letters, symbols, digits & spaces are all shifted by both Caesar Shifts.",
                 bg=BG, fg=TEXT_LT, font=("Segoe UI", 10)).pack(pady=(2, 8))

    # ══════════════════════════════════════════════════════════════════════════
    #  COUNTER / KEY HANDLER
    # ══════════════════════════════════════════════════════════════════════════
    def _on_key(self, event=None):
        content = self.text_panel.get("1.0", "end-1c")
        count   = len(content)
        if count > CHAR_LIMIT:
            self.text_panel.delete(f"1.0+{CHAR_LIMIT}c", tk.END)
            count = CHAR_LIMIT
        self._update_counter(count)

    def _update_counter(self, count):
        fg = "#ff6b6b" if count >= WARN_AT else TEXT_DIM
        self._counter_label.config(text=f"{count} / {CHAR_LIMIT}", fg=fg)

    # ══════════════════════════════════════════════════════════════════════════
    #  UNDO
    # ══════════════════════════════════════════════════════════════════════════
    def _push_undo(self, text):
        if text:
            self._undo_stack.append(text)
            if len(self._undo_stack) > 10:
                self._undo_stack.pop(0)

    def _undo(self):
        if not self._undo_stack:
            messagebox.showinfo("Nothing to Undo", "No previous state to restore.")
            return
        prev = self._undo_stack.pop()
        self.text_panel.delete("1.0", tk.END)
        self.text_panel.insert("1.0", prev)
        self._update_counter(len(prev))

    # ══════════════════════════════════════════════════════════════════════════
    #  ACTIONS
    # ══════════════════════════════════════════════════════════════════════════
    def _do_encrypt(self):
        content = self.text_panel.get("1.0", tk.END).strip()
        if not content:
            messagebox.showwarning("No Message", "Please enter a message to encrypt.")
            return
        shift1 = self._get_shift("Shift 1", self.shift_var, "encrypt")
        if shift1 is None:
            return

        shift2 = self._random_shift2()
        result = caesar_cipher(caesar_cipher(content, shift1, encrypt=True),
                               shift2, encrypt=True)

        self._push_undo(content)
        self._last_shift2 = shift2
        self._shift2_var.set(str(shift2))
        self._load_text(result)
        _write_log("encrypt", shift1, shift2, content, result)
        self._show_keys_dialog(shift1, shift2)

    def _do_decrypt(self):
        content = self.text_panel.get("1.0", tk.END).strip()
        if not content:
            messagebox.showwarning("No Message", "Please enter a message to decrypt.")
            return
        shift1 = self._get_shift("Shift 1", self.shift_var,  "decrypt")
        if shift1 is None:
            return
        shift2 = self._get_shift("Shift 2", self._shift2_var, "decrypt")
        if shift2 is None:
            return

        result = caesar_cipher(caesar_cipher(content, shift2, encrypt=False),
                               shift1, encrypt=False)

        self._push_undo(content)
        self._last_shift2 = shift2
        self._load_text(result)
        _write_log("decrypt", shift1, shift2, content, result)

    def _clear_all(self):
        existing = self.text_panel.get("1.0", tk.END).strip()
        if existing:
            self._push_undo(existing)
        self.text_panel.delete("1.0", tk.END)
        self.shift_var.set("0")
        self._shift2_var.set("")
        self._last_shift2 = None
        self._update_counter(0)

    # ── Keys dialog ───────────────────────────────────────────────────────────
    def _show_keys_dialog(self, shift1, shift2):
        dlg = tk.Toplevel(self.root)
        dlg.title("Encryption Keys")
        dlg.configure(bg=BG)
        dlg.resizable(False, False)
        dlg.grab_set()

        dw, dh = 360, 220
        dlg.update_idletasks()
        dlg.geometry(f"{dw}x{dh}+"
                     f"{self.root.winfo_x() + (self.root.winfo_width()  - dw)//2}+"
                     f"{self.root.winfo_y() + (self.root.winfo_height() - dh)//2}")

        tk.Label(dlg, text="✓  Message Encrypted",
                 bg=BG, fg=ACCENT_LT, font=("Segoe UI", 13, "bold")).pack(pady=(20, 4))
        tk.Label(dlg, text="Share both keys with your recipient:",
                 bg=BG, fg=TEXT_DIM, font=("Segoe UI", 9)).pack()

        kf = tk.Frame(dlg, bg=CARD, highlightbackground=DIVIDER, highlightthickness=1)
        kf.pack(padx=30, pady=(12, 0), fill="x")
        inner = tk.Frame(kf, bg=CARD)
        inner.pack(pady=10)
        tk.Label(inner, text=f"Shift 1:  {shift1}",
                 bg=CARD, fg=TEXT_LT,   font=("Segoe UI", 14, "bold")).pack()
        tk.Label(inner, text=f"Shift 2:  {shift2}",
                 bg=CARD, fg=ACCENT_LT, font=("Segoe UI", 14, "bold")).pack()

        GlossyButton(dlg, text="OK", command=dlg.destroy,
                     base_color=BTN_SEC, width=90, height=32, font=FONT_BTN
                     ).pack(pady=(16, 0))

    # ══════════════════════════════════════════════════════════════════════════
    #  CLIPBOARD & FILE I/O — shared helpers
    # ══════════════════════════════════════════════════════════════════════════
    def _get_clipboard(self):
        try:
            return pyperclip.paste() if PYPERCLIP else self.root.clipboard_get()
        except Exception:
            return ""

    def _set_clipboard(self, text):
        if PYPERCLIP:
            pyperclip.copy(text)
        else:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)

    def _load_text(self, text):
        """Replace panel content and update counter. Does NOT push undo."""
        self.text_panel.delete("1.0", tk.END)
        self.text_panel.insert("1.0", text)
        self._update_counter(len(text))
        self.text_panel.focus_set()

    def _confirm_overwrite(self, title):
        """Return True if panel is empty or user confirms overwrite."""
        existing = self.text_panel.get("1.0", tk.END).strip()
        if not existing:
            return True
        if messagebox.askyesno(title,
                               "The panel already has content.\n"
                               "This will replace it. Continue?"):
            self._push_undo(existing)
            return True
        return False

    def _copy_text(self):
        content = self.text_panel.get("1.0", tk.END).strip()
        if not content:
            messagebox.showinfo("Nothing to Copy", "There is no text to copy.")
            return
        self._set_clipboard(content)
        show_toast(self.root, "✓  Copied to clipboard!")

    def _paste_text(self):
        text = self._get_clipboard()
        if not text:
            messagebox.showinfo("Nothing to Paste", "The clipboard is empty.")
            return
        self._load_from_raw(text, "Overwrite Content?")

    def _import_message(self):
        path = filedialog.askopenfilename(
            title="Import Message",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            parent=self.root
        )
        if not path:
            return
        try:
            with open(path, encoding="utf-8") as f:
                raw = f.read()
        except OSError as e:
            messagebox.showerror("Import Failed", f"Could not read file:\n{e}")
            return
        self._load_from_raw(raw, "Overwrite Content?")

    def _load_from_raw(self, raw, overwrite_title):
        """Parse raw text for embedded shifts, confirm overwrite, then load."""
        shift1, shift2, text = self._extract_shifts(raw)
        if len(text) > CHAR_LIMIT:
            messagebox.showerror(
                "Content Too Long",
                f"The text contains {len(text):,} characters.\n"
                f"The maximum allowed is {CHAR_LIMIT:,}."
            )
            return
        if not self._confirm_overwrite(overwrite_title):
            return
        self._load_text(text)
        if shift1 is not None and shift2 is not None:
            self._apply_detected_shifts(shift1, shift2)

    def _export_message(self):
        content = self.text_panel.get("1.0", tk.END).strip()
        if not content:
            messagebox.showinfo("Nothing to Export", "Encrypt a message first, then export.")
            return
        shift1 = self._get_shift("Shift 1", self.shift_var, "encrypt")
        if shift1 is None:
            return
        if self._last_shift2 is None:
            messagebox.showwarning("No Shift 2",
                                   "Encrypt a message first so both shifts are known.")
            return
        shift2 = self._last_shift2

        now          = datetime.now()
        default_name = f"caesar_cipher_{now.strftime('%d-%b-%Y-%H%M').lower()}.txt"
        path = filedialog.asksaveasfilename(
            title="Export Encrypted Message",
            initialfile=default_name,
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            parent=self.root
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self._embed_shifts(shift1, shift2, content))
            show_toast(self.root, "✓  Message exported!")
        except OSError as e:
            messagebox.showerror("Export Failed", f"Could not save file:\n{e}")

    # ══════════════════════════════════════════════════════════════════════════
    #  DUAL-SHIFT EMBED / EXTRACT
    # ══════════════════════════════════════════════════════════════════════════
    @staticmethod
    def _embed_shifts(shift1, shift2, message):
        token1 = caesar_cipher(CODEBOOK_1, shift1, encrypt=True)
        token2 = caesar_cipher(CODEBOOK_2, shift2, encrypt=True)
        return f"{token1}\n{token2}\n{message}"

    @staticmethod
    def _extract_shifts(text):
        """
        Detect both shifts from the first two lines.
        Returns (shift1, shift2, body) or (None, None, original_text).
        """
        lines = text.split("\n", 2)
        if len(lines) < 3:
            return None, None, text
        c1, c2, rest = lines
        if len(c1) != len(CODEBOOK_1) or len(c2) != len(CODEBOOK_2):
            return None, None, text

        shift1 = next(
            (s for s in range(SHIFT_MIN, SHIFT_MAX + 1) if s != 0 and
             caesar_cipher(c1, s, encrypt=False) == CODEBOOK_1),
            None
        )
        if shift1 is None:
            return None, None, text

        shift2 = next(
            (s for s in range(SHIFT_MIN, SHIFT_MAX + 1) if s != 0 and
             caesar_cipher(c2, s, encrypt=False) == CODEBOOK_2),
            None
        )
        if shift2 is None:
            return None, None, text

        return shift1, shift2, rest

    def _apply_detected_shifts(self, shift1, shift2):
        self.shift_var.set(str(shift1))
        self._shift2_var.set(str(shift2))
        self._last_shift2 = shift2
        show_toast(self.root, f"✓  Shifts detected — Shift 1: {shift1}, Shift 2: {shift2}")
