#!/usr/bin/env bash
# Install imgs: links the scripts into ~/.local/bin, sets GNOME hotkeys, autostart and the bot service.
# Run again after pulling updates — it is safe to repeat.
set -euo pipefail
cd "$(dirname "$(realpath "$0")")"
REPO="$PWD"
BIN="$HOME/.local/bin"
mkdir -p "$BIN" "$HOME/.config/autostart" "$HOME/.config/systemd/user" "$HOME/.config/imgs-bot"

need() { command -v "$1" >/dev/null || echo "⚠  missing: $1 ($2)"; }
need wl-copy "sudo apt install wl-clipboard"
need flameshot "only for 'imgs shot'"
python3 -c 'import gi; gi.require_version("Gtk","3.0")' 2>/dev/null || echo "⚠  missing: python3-gi (GTK 3)"
python3 -c 'import cairo' 2>/dev/null || echo "⚠  missing: python3-cairo"

for f in imgs imgs-panel imgs-bot imgs_history.py; do
  chmod +x "bin/$f"
  ln -sfn "$REPO/bin/$f" "$BIN/$f"
done
echo "✓ scripts linked into $BIN"

# GNOME hotkeys: Super+Shift+A add, Super+Shift+V paste, Super+Shift+I panel
B=/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings
S=org.gnome.settings-daemon.plugins.media-keys.custom-keybinding
setkey() { gsettings set "$S:$B/$1/" name "$2"; gsettings set "$S:$B/$1/" command "$3"; gsettings set "$S:$B/$1/" binding "$4"; }
setkey imgs-add   'imgs: add image' "$BIN/imgs add"   '<Shift><Super>a'
setkey imgs-paste 'imgs: paste all' "$BIN/imgs paste" '<Shift><Super>v'
setkey imgs-panel 'imgs: panel'     "$BIN/imgs-panel" '<Shift><Super>i'
python3 - "$B" <<'PY'
import ast, subprocess, sys
B = sys.argv[1]
key = ["org.gnome.settings-daemon.plugins.media-keys", "custom-keybindings"]
cur = ast.literal_eval(subprocess.run(["gsettings", "get", *key], capture_output=True, text=True).stdout.replace("@as ", ""))
for n in ("imgs-add", "imgs-paste", "imgs-panel"):
    if f"{B}/{n}/" not in cur:
        cur.append(f"{B}/{n}/")
subprocess.run(["gsettings", "set", *key, str(cur)], check=True)
PY
echo "✓ hotkeys: Super+Shift+A / V / I"

sed "s|@HOME@|$HOME|g" config/imgs-panel.desktop.in > "$HOME/.config/autostart/imgs-panel.desktop"
echo "✓ panel starts at login (hidden, icon in the top bar)"

cp config/imgs-bot.service "$HOME/.config/systemd/user/imgs-bot.service"
systemctl --user daemon-reload
if grep -q '^TOKEN=' "$HOME/.config/imgs-bot/env" 2>/dev/null; then
  systemctl --user enable --now imgs-bot >/dev/null 2>&1 && systemctl --user restart imgs-bot
  echo "✓ Telegram bot running"
else
  echo "• Telegram bot: put TOKEN=<token from @BotFather> into ~/.config/imgs-bot/env, then:"
  echo "    systemctl --user enable --now imgs-bot"
fi

# restart the panel so it uses the new code
if [ -f "${XDG_RUNTIME_DIR:-/tmp}/imgs-panel.pid" ]; then
  kill "$(cat "${XDG_RUNTIME_DIR:-/tmp}/imgs-panel.pid")" 2>/dev/null || true; sleep 1
fi
setsid -f "$BIN/imgs-panel" --hidden >/dev/null 2>&1 || true
echo "✓ done"
