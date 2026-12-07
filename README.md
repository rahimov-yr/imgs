# imgs

Collect several images and paste them into the terminal at once (for example into Claude Code).
For Ubuntu / GNOME on Wayland.

## How it works

- **Panel in the top bar.** The icon shows how many images are collected. One click opens a drop-down
  strip with thumbnails; a click elsewhere hides it (📌 keeps it open). It adds every image you copy
  automatically: Telegram «Copy image», browser, screenshots, or files dragged onto it.
- **Telegram bot.** Select many images in any chat → Forward → your bot. They download in parallel
  (progress bar in the chat, desktop notification at the end) and appear on the panel.
- **To the terminal.** «В терминал» pastes the image paths into the tmux pane you typed in last
  (bracketed paste, so Claude Code attaches them as images). «Копировать» puts the paths in the clipboard.
- **History.** Every paste is archived as a group: view it, put it back on the panel, paste it again,
  or delete it.

| Keys | Action |
|---|---|
| Super+Shift+I | show / hide the panel |
| Super+Shift+A | add the image in the clipboard |
| Super+Shift+V | copy the paths of all collected images |

Command line: `imgs add | paste | list | clear | shot | history | panel`.

## Install

```bash
git clone https://github.com/rahimov-yr/imgs.git ~/Desktop/imgs
~/Desktop/imgs/install.sh
```

Needs `wl-clipboard`, `python3-gi` (GTK 3), `python3-cairo`, `tmux`; `flameshot` for `imgs shot`.
The panel's icon uses the AppIndicator extension with legacy tray icons enabled (on by default in Ubuntu).

### Telegram bot

1. In @BotFather: `/newbot` → copy the token.
2. `echo 'TOKEN=<token>' > ~/.config/imgs-bot/env && chmod 600 ~/.config/imgs-bot/env`
3. `systemctl --user enable --now imgs-bot`
4. Open your bot and press **Start**: the first user to do so becomes its only owner.

Commands in the chat: `/paste`, `/count`, `/clear`.

## Files

- `bin/imgs`: CLI and hotkey actions
- `bin/imgs-panel`: the panel (GTK 3 under XWayland, so it stays on top and sees the clipboard)
- `bin/imgs-bot`: the Telegram bot (long polling, standard library only)
- `bin/imgs_history.py`: shared history of pasted groups
- Data: `~/Pictures/clip-stack/` (`.stack` holds the panel list, `history.json` the history). Files that are
  neither on the panel nor in the history are deleted after 7 days.
