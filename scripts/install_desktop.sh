#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
APP_DIR="$HOME/.local/share/applications"
MIME_DIR="$HOME/.local/share/mime/packages"
ICON_DIR="$HOME/.local/share/icons/hicolor/scalable/apps"
THUMBNAILER_DIR="$HOME/.local/share/thumbnailers"
BIN_DIR="$HOME/.local/bin"
if command -v xdg-user-dir >/dev/null 2>&1; then
  DESKTOP_DIR="$(xdg-user-dir DESKTOP)"
else
  DESKTOP_DIR="$HOME/Desktop"
fi
mkdir -p "$APP_DIR" "$MIME_DIR" "$DESKTOP_DIR" "$ICON_DIR" "$BIN_DIR" "$THUMBNAILER_DIR"
cp "$PROJECT_DIR/desktop/pes-viewer-mime.xml" "$MIME_DIR/visualizador-pes.xml"
cp "$PROJECT_DIR/assets/pes-viewer.svg" "$ICON_DIR/visualizador-pes.svg"
cat > "$BIN_DIR/visualizador-pes" <<EOF
#!/usr/bin/env bash
set -euo pipefail
exec "$PROJECT_DIR/venv/bin/python" "$PROJECT_DIR/file.py" "\$@"
EOF
cat > "$BIN_DIR/visualizador-pes-thumbnailer" <<EOF
#!/usr/bin/env bash
set -euo pipefail
export QT_QPA_PLATFORM=offscreen
exec "$PROJECT_DIR/venv/bin/python" "$PROJECT_DIR/scripts/pes_thumbnailer.py" "\$1" "\$2" "\${3:-256}"
EOF
sed \
  -e "s#__BIN_PATH__#$BIN_DIR/visualizador-pes#g" \
  -e "s#__ICON_PATH__#$ICON_DIR/visualizador-pes.svg#g" \
  "$PROJECT_DIR/desktop/pes-viewer.desktop" > "$APP_DIR/visualizador-pes.desktop"
cat > "$THUMBNAILER_DIR/visualizador-pes.thumbnailer" <<EOF
[Thumbnailer Entry]
TryExec=$BIN_DIR/visualizador-pes-thumbnailer
Exec=$BIN_DIR/visualizador-pes-thumbnailer %i %o %s
MimeType=application/x-pes-embroidery;
EOF
chmod +x "$APP_DIR/visualizador-pes.desktop"
chmod +x "$BIN_DIR/visualizador-pes"
chmod +x "$BIN_DIR/visualizador-pes-thumbnailer"
cp "$APP_DIR/visualizador-pes.desktop" "$DESKTOP_DIR/Visualizador PES.desktop"
chmod +x "$DESKTOP_DIR/Visualizador PES.desktop"
if command -v update-mime-database >/dev/null 2>&1; then
  update-mime-database "$HOME/.local/share/mime"
fi
if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database "$APP_DIR"
fi
if command -v xdg-mime >/dev/null 2>&1; then
  xdg-mime default visualizador-pes.desktop application/x-pes-embroidery || true
fi
printf 'Instalação concluída.\n'
printf 'Launcher: %s\n' "$APP_DIR/visualizador-pes.desktop"
printf 'Atalho na área de trabalho: %s\n' "$DESKTOP_DIR/Visualizador PES.desktop"
