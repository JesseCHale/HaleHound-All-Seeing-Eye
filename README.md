```text
 ██░ ██  ▄▄▄       ██▓    ▓█████  ██░ ██  ▒█████   █    ██  ███▄    █ ▓█████▄
▓██░ ██▒▒████▄    ▓██▒    ▓█   ▀ ▓██░ ██▒▒██▒  ██▒ ██  ▓██▒ ██ ▀█   █ ▒██▀ ██▌
▒██▀▀██░▒██  ▀█▄  ▒██░    ▒███   ▒██▀▀██░▒██░  ██▒▓██  ▒██░▓██  ▀█ ██▒░██   █▌
░▓█ ░██ ░██▄▄▄▄██ ▒██░    ▒▓█  ▄ ░▓█ ░██ ▒██   ██░▓▓█  ░██░▓██▒  ▐▌██▒░▓█▄   ▌
░▓█▒░██▓ ▓█   ▓██▒░██████▒░▒████▒░▓█▒░██▓░ ████▓▒░▒▒█████▓ ▒██░   ▓██░░▒████▓
 ▒ ░░▒░▒ ▒▒   ▓▒█░░ ▒░▓  ░░░ ▒░ ░ ▒ ░░▒░▒░ ▒░▒░▒░ ░▒▓▒ ▒ ▒ ░ ▒░   ▒ ▒  ▒▒▓  ▒
 ▒ ░▒░ ░  ▒   ▒▒ ░░ ░ ▒  ░ ░ ░  ░ ▒ ░▒░ ░  ░ ▒ ▒░ ░░▒░ ░ ░ ░ ░░   ░ ▒░ ░ ▒  ▒
 ░  ░░ ░  ░   ▒     ░ ░      ░    ░  ░░ ░░ ░ ░ ▒   ░░░ ░ ░    ░   ░ ░  ░ ░  ░
 ░  ░  ░      ░  ░    ░  ░   ░  ░ ░  ░  ░    ░ ░     ░              ░    ░
```

# HaleHound™ — All-Seeing ASCII Eye

**By [JesseCHale](https://github.com/JesseCHale) | [HaleHound.com](https://halehound.com)**

Interactive 3D sphere-projected anatomical crimson ASCII eye with falling volcanic ash and rising brimstone embers — runs either as a **standalone 60 FPS full-screen cursor-tracking browser screensaver** (`index.html`) or as a **zero-dependency Python 3 terminal screensaver** (`eye.py`).

![HaleHound™ All-Seeing ASCII Eye Preview](preview.gif)

Live demo: **https://jessechale.github.io/HaleHound-All-Seeing-Eye/**

---

## Modes & Controls

- **Predator** — 3D spherical eyeball with delicate bloodshot sclera capillaries, fibrous crimson-ember stroma iris, wet corneal catchlight, blinking eyelids, live pupillary reflex, falling volcanic ash, rising brimstone embers, and full-window cursor tracking.
- **Crimson Seal** — Rotating geometric hexagram projected onto the curved 3D cornea. Click the cornea 3 times to crack and shatter the seal into spinning ASCII shards.
- **Thorny Bloom** — Thorny crimson petals unfurl around the orbital socket and snap shut when provoked.

---

## Option 1: Standalone Browser / Desktop Screensaver

1. Clone or download this repo and open `index.html` locally (single self-contained file, works offline), or open the live GitHub Pages URL above.
2. Move your cursor anywhere on screen to be watched. Click the cornea to provoke / crack / shatter.
3. Press `F` (or click **FULLSCREEN**) for fullscreen mode.

### Use as a Lock-Screen Screensaver
- **macOS:** Install [WebViewScreenSaver](https://github.com/liquidx/webviewscreensaver), open **System Settings -> Screen Saver -> WebViewScreenSaver -> Options**, and point it to `https://jessechale.github.io/HaleHound-All-Seeing-Eye/` or your local `file:///path/to/index.html`.
- **Windows:** Install [Lively Wallpaper](https://www.rocksdanister.com/lively/) or [WebPageScreensaver](https://github.com/cwc/web-page-screensaver) and add `index.html` or the GitHub Pages URL.

---

## Option 2: Terminal Screensaver (macOS / Linux / Windows)

Pure Python 3 with 24-bit ANSI truecolor. No `pip install` needed.

```bash
git clone https://github.com/JesseCHale/HaleHound-All-Seeing-Eye.git
cd HaleHound-All-Seeing-Eye
python3 eye.py
```

Or run directly without cloning:

```bash
# macOS / Linux
curl -sL https://raw.githubusercontent.com/JesseCHale/HaleHound-All-Seeing-Eye/main/eye.py | python3
```

```powershell
# Windows (PowerShell / Windows Terminal)
irm https://raw.githubusercontent.com/JesseCHale/HaleHound-All-Seeing-Eye/main/eye.py | python
```

### Terminal Keys & Flags
- `--fps 24` — target frame rate
- `--mode predator|seal|bloom` — starting mode
- `1` / `2` / `3` — switch modes
- `Space` — blink
- `c` — provoke / crack & shatter seal
- `q` or `Ctrl+C` — exit cleanly

---

## License & Trademark

- **Source Code:** Released under the **[MIT License](LICENSE)** — Copyright (c) 2026 Jesse C. Hale.
- **Trademark Notice:** See **[TRADEMARK.md](TRADEMARK.md)** — **HaleHound™** and the HaleHound name, wordmark, ASCII branding, and [HaleHound.com](https://halehound.com) are trademarks of Jesse C. Hale. The MIT License applies to the source code only and does **not** grant permission to use the **HaleHound™** trademark, logo, or branding to market, endorse, or sell derivative or competing products without prior written permission.
