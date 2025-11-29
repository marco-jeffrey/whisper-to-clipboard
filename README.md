# Whisper CLI

## Overview

`whisper_app.py` is a minimal macOS command‑line tool that records audio via a global keyboard shortcut, sends it to the local Whisper model, and copies the transcription to the clipboard.

## Prerequisites

- **uv** – a fast Python package manager. Install it with Homebrew:
  ```bash
  brew install uv
  ```
- **macOS function keys** – macOS defaults the top‑row keys (F1, F2, …) to system controls (brightness, volume, playback). To make the shortcut work, open **System Settings → Keyboard → Keyboard Shortcuts** and enable **Use F1, F2, … as standard function keys** (or press `Fn` + the key).

## Installation

```bash
# Clone the repository (if you haven't already)
git clone https://github.com/yourusername/whisper-cli.git
cd whisper-cli

# Install dependencies using uv
uv sync
```

## Usage

1. Ensure the global shortcut is set (default is `⌘ + F1`).
2. Press the shortcut to start recording. Speak your phrase.
3. Release the shortcut – the app will transcribe the audio and copy the text to the clipboard.
4. A menu‑bar icon indicates when recording is active.

## Running directly

You can also run the app manually:

```bash
uv run python whisper_app.py
```

## Configuration

The application reads its settings from `config.toml` located in the project root.

### Changing the shortcut

Edit the `shortcut` entry in `config.toml`. The format is `<modifier>+<key>` (e.g., `cmd+F2`). After saving, restart the app for the change to take effect.

### Selecting a different Whisper model

Edit the `model` entry in `config.toml`. Available models are listed in the file as comments. Choose one, e.g.:

```toml
model = "mlx-community/whisper-base"
```

Save the file and restart the app.

## Troubleshooting

- **Notifications not showing** – make sure an `Info.plist` with a valid `CFBundleIdentifier` exists in the app bundle.
- **Keyboard shortcut not triggering** – verify the function‑key setting above and that no other app intercepts `⌘ + F1`.

Enjoy hands‑free transcription on macOS!
