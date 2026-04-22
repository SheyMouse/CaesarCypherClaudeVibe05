# 🔐 Caesar Cipher — Version 5.0

A desktop encryption tool built with Python and tkinter, implementing an extended Caesar Cipher with **dual-shift encryption** covering the full range of printable ASCII characters.

---

## Table of Contents

- [A Brief History](#a-brief-history)
- [Features](#features)
- [Requirements](#requirements)
- [How to Run](#how-to-run)
- [How the Cipher Works](#how-the-cipher-works)
- [The Two Shifts](#the-two-shifts)
- [Importing & Exporting](#importing--exporting)
- [Test Logging](#test-logging)
- [Project Structure](#project-structure)
- [Editing the Help Content](#editing-the-help-content)
- [Limitations](#limitations)
- [Changelog](#changelog)
- [License](#license)

---

## A Brief History

The Caesar Cipher is one of the oldest and simplest encryption techniques known to exist. It takes its name from Julius Caesar, who used it in his private correspondence around 58 BC to protect military communications. The Roman historian Suetonius documented its use, noting that Caesar shifted each letter of the alphabet by three positions — so **A** became **D**, **B** became **E**, and so on.

Today the Caesar Cipher is considered trivially breakable — there are only 25 possible shifts to try — but it remains one of the most important ciphers in history. This app extends the classical Caesar Cipher beyond letters to encompass the full printable ASCII character set, and adds a second cipher pass with an independently generated shift, significantly increasing the complexity.

---

## Features

- **Dual-shift encryption** — every message is encrypted twice: first with Shift 1 (user-set), then with Shift 2 (auto-generated). Both must be known to decrypt.
- Encrypts and decrypts **letters, symbols, digits, punctuation and spaces**
- Extended shift range of **-94 to 94** covering the full printable ASCII pool
- **🎲 Random Shift 1 generator** — generate an unpredictable Shift 1 at the click of a button
- **Encryption Keys panel** — both shifts displayed together in a clearly labelled bordered group
- **Keys dialog after encrypting** — shows both shifts so the user can note and share them
- **Import and export** encrypted messages as timestamped text files
- **Automatic shift detection** on import and paste — both shifts are embedded as hidden tokens and restored automatically
- **Single message panel** — text is entered, encrypted, and decrypted in the same box
- **1,000 character limit** with a live character counter that warns as you approach the limit
- **Auto-hide scrollbar** — appears only when content overflows the message box
- **Splash screen** on launch — auto-dismisses after 10 seconds with a skip button
- **Toast notifications** — subtle fade-in/fade-out confirmations for copy, export and shift detection
- **10-level undo** stack
- **Test logging** — every encrypt and decrypt is appended to `testing.txt` for review
- **Web 2.0 dark-mode UI** with glossy custom buttons and smooth hover effects
- **Editable help file** (`help.txt`) — update help content without touching any Python
- Fully **modular codebase** — clean separation of concerns across seven focused modules

---

## Requirements

- Python **3.8** or later
- **pyperclip** — for persistent clipboard support (`pip install pyperclip`)

> pyperclip is optional. If not installed, the app falls back to tkinter's built-in clipboard, which clears when the app is closed.

---

## How to Run

1. Place all project files in the same folder
2. Optionally install the recommended dependency:

```bash
pip install pyperclip
```

3. Open a terminal in that folder and run:

```bash
python caesar_cipher.py
```

4. The splash screen appears for 10 seconds — click **▶ Get Started** to skip straight in
5. Type your message, set Shift 1, then click **ENCRYPT** or **DECRYPT**

---

## How the Cipher Works

Each character is shifted along its character pool by the shift value:

| Character type | Shift pool | Example (Shift = 3) |
|---|---|---|
| Uppercase letters | A – Z (26 chars) | `A` → `D`   `Z` → `C` |
| Lowercase letters | a – z (26 chars) | `a` → `d`   `z` → `c` |
| Symbols, digits, spaces | Full printable ASCII (95 chars) | `!` → `$`   `?` → `B` |

With dual-shift encryption, the message is passed through the cipher **twice** — once with Shift 1, then again with Shift 2. Decryption reverses this in the opposite order: Shift 2 is undone first, then Shift 1.

---

## The Two Shifts

**Shift 1** is set by the user before encrypting. Use the spinbox arrows to choose a value, or click 🎲 Random to generate one unpredictably.

**Shift 2** is generated automatically each time you click Encrypt. It appears immediately in the Encryption Keys panel and in the dialog shown after encrypting.

> ⚠️ Both the sender and recipient **must** use the same Shift 1 and Shift 2 to communicate successfully. Share both numbers with your recipient before sending the encrypted message.

Both shifts accept any integer from **-94 to +94**, excluding zero.

---

## Importing & Exporting

**Exporting** saves the encrypted message to a `.txt` file with a timestamped default name, for example `caesar_cipher_21-apr-2026-1430.txt`. Both shifts are embedded as two hidden token lines at the top of the file — they carry no obvious meaning to a casual reader, but allow the app to detect and restore both shifts automatically on import.

**Importing** opens a file dialog and loads the file into the message panel. If the file was exported by this app, both shifts are detected and applied automatically.

**Paste** also supports automatic shift detection — if you paste an exported message, both shifts are detected and set.

---

## Test Logging

Every time you click Encrypt or Decrypt, a log entry is prepended to **`testing.txt`** in the same folder as the app. Each entry records:

- Timestamp
- Action (ENCRYPT or DECRYPT)
- Shift 1 and Shift 2
- The original message
- The resulting message

This file is intended for development and testing. It can be deleted at any time — the app will recreate it on the next operation.

---

## Project Structure

```
caesar_cipher/
│
├── caesar_cipher.py   ← Entry point — run this to launch the app
├── main_window.py     ← Main UI layout, buttons and action logic
├── splash.py          ← Splash screen (auto-dismisses after 10 seconds)
├── help_window.py     ← Help popup and help.txt file reader
├── widgets.py         ← GlossyButton widget and colour utilities
├── cipher.py          ← Core encryption and decryption logic
├── constants.py       ← Colour palette, fonts and limit definitions
│
├── help.txt           ← Help content (plain text, edit freely)
├── testing.txt        ← Auto-generated test log (created on first use)
└── README.md          ← This file
```

### Module Dependencies

```
caesar_cipher.py  →  constants, splash, main_window
main_window.py    →  constants, cipher, widgets, help_window
splash.py         →  constants, widgets, help_window
help_window.py    →  constants, widgets
widgets.py        →  tkinter only
cipher.py         →  pure Python, no imports
constants.py      →  pure Python, no imports
```

---

## Editing the Help Content

Open `help.txt` in any text editor. The format is:

- The **opening block** (before any `[SECTION]` tag) is the intro paragraph
- `[SECTION] Your Title` starts a new section with a styled heading
- `[EXAMPLE] Some text` renders in a dimmed italic style
- Any other line renders as normal body text

Changes take effect the next time the Help window is opened — no restart required.

---

## Limitations

- The Caesar Cipher is **not secure** by modern cryptographic standards, even with dual shifts. Do not use it to protect sensitive information.
- The 1,000 character limit is intentional — this tool is designed for short messages.
- Both shifts are essentially a shared password. Anyone who knows them can decrypt the message.

---

## Changelog

### Version 5.0
**New features**
- Dual-shift encryption — messages are now encrypted with two independent Caesar Shifts in sequence
- Shift 2 is auto-generated at encrypt time and displayed in the new Encryption Keys panel
- Shift 2 spinbox is editable, allowing recipients to enter a known Shift 2 manually for decryption
- Keys dialog shown after encrypting, displaying both shifts for the user to note and share
- Both shifts are embedded in exported files and auto-detected on import and paste
- Test logging — every encrypt and decrypt operation is recorded in `testing.txt`
- Splash screen redesigned: auto-dismisses after 10 seconds with a skip button; no longer asks the user to choose a mode

**Changes**
- Single message panel replaces the two-panel (Plain Text / Cypher Text) layout — text is entered, encrypted, and decrypted in the same box
- Encrypt and Decrypt are now parallel action buttons rather than mode selectors
- Toolbar redesigned with a bordered Encryption Keys group showing both shifts stacked vertically
- Utility buttons (Export, Copy, Paste, Import, Undo) moved to a dedicated second row below the action buttons
- Auto-hide scrollbar replaces always-visible scrollbar
- Message box height reduced for a more compact on-screen footprint

### Version 4.0
- Import and export of encrypted messages as timestamped text files
- Automatic Caesar Shift detection on import and paste
- 🎲 Random Caesar Shift generator
- Optional pyperclip dependency for persistent clipboard support

### Version 3.0
- Initial release

---

## License

This project is released for educational and personal use.
