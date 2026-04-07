#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
BUILD_DIR="$PROJECT_DIR/build"
APPDIR="$BUILD_DIR/VisualizadorPES.AppDir"
DIST_DIR="$PROJECT_DIR/dist"
PYI_DIST_DIR="$BUILD_DIR/appimage-dist"
PYINSTALLER_BIN="$PROJECT_DIR/venv/bin/pyinstaller"
APPIMAGETOOL="$BUILD_DIR/appimagetool.AppImage"

cd "$PROJECT_DIR"

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 não encontrado no sistema."
  exit 1
fi

if [ ! -d "$PROJECT_DIR/venv" ]; then
  echo "Virtualenv não encontrada. Rode ./install.sh primeiro."
  exit 1
fi

source "$PROJECT_DIR/venv/bin/activate"
python -m pip install --upgrade pip
python -m pip install -r "$PROJECT_DIR/requirements.txt" pyinstaller

rm -rf "$APPDIR" "$PYI_DIST_DIR" "$BUILD_DIR/pyinstaller"
mkdir -p "$BUILD_DIR"

"$PYINSTALLER_BIN" \
  --noconfirm \
  --clean \
  --windowed \
  --name VisualizadorPES \
  --onedir \
  --distpath "$PYI_DIST_DIR" \
  --workpath "$BUILD_DIR/pyinstaller" \
  file.py

mkdir -p "$APPDIR/usr/bin"
cp -r "$PYI_DIST_DIR/VisualizadorPES"/* "$APPDIR/usr/bin/"

cat > "$APPDIR/AppRun" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PATH="$HERE/usr/bin:$PATH"
exec "$HERE/usr/bin/VisualizadorPES" "$@"
EOF
chmod +x "$APPDIR/AppRun"

cat > "$APPDIR/visualizador-pes.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=Visualizador PES
Comment=Abra e visualize arquivos de bordado PES
Exec=VisualizadorPES %f
Icon=visualizador-pes
Terminal=false
Categories=Graphics;
MimeType=application/x-pes-embroidery;
StartupNotify=true
EOF

cp "$PROJECT_DIR/assets/pes-viewer.svg" "$APPDIR/visualizador-pes.svg"
cp "$PROJECT_DIR/assets/pes-viewer.svg" "$APPDIR/.DirIcon"

if [ ! -f "$APPIMAGETOOL" ]; then
  echo "Baixando appimagetool..."
  curl -L "https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage" -o "$APPIMAGETOOL"
  chmod +x "$APPIMAGETOOL"
fi

ARCH=x86_64 "$APPIMAGETOOL" "$APPDIR" "$DIST_DIR/VisualizadorPES-x86_64.AppImage"

echo
echo "AppImage gerado em:"
echo "  $DIST_DIR/VisualizadorPES-x86_64.AppImage"
