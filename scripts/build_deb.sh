#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
BUILD_DIR="$PROJECT_DIR/build"
DIST_DIR="$PROJECT_DIR/dist"
PYI_DIST_DIR="$BUILD_DIR/deb-dist"
PKG_NAME="visualizador-pes"
APP_NAME="VisualizadorPES"
VERSION="1.0.0"
ARCH="amd64"
PKG_ROOT="$BUILD_DIR/${PKG_NAME}_${VERSION}_${ARCH}"
APP_ROOT="$PKG_ROOT/opt/$PKG_NAME"
PYINSTALLER_BIN="$PROJECT_DIR/venv/bin/pyinstaller"

cd "$PROJECT_DIR"

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 nao encontrado no sistema."
  exit 1
fi

if ! command -v dpkg-deb >/dev/null 2>&1; then
  echo "dpkg-deb nao encontrado no sistema."
  exit 1
fi

if [ ! -d "$PROJECT_DIR/venv" ]; then
  echo "Virtualenv nao encontrada. Rode ./install.sh primeiro."
  exit 1
fi

source "$PROJECT_DIR/venv/bin/activate"
python -m pip install --upgrade pip
python -m pip install -r "$PROJECT_DIR/requirements.txt" pyinstaller

rm -rf "$PKG_ROOT" "$PYI_DIST_DIR" "$BUILD_DIR/pyinstaller"
mkdir -p \
  "$APP_ROOT" \
  "$PKG_ROOT/DEBIAN" \
  "$PKG_ROOT/usr/bin" \
  "$PKG_ROOT/usr/share/applications" \
  "$PKG_ROOT/usr/share/icons/hicolor/scalable/apps" \
  "$PKG_ROOT/usr/share/mime/packages"

"$PYINSTALLER_BIN" \
  --noconfirm \
  --clean \
  --windowed \
  --name "$APP_NAME" \
  --onedir \
  --distpath "$PYI_DIST_DIR" \
  --workpath "$BUILD_DIR/pyinstaller" \
  file.py

cp -r "$PYI_DIST_DIR/$APP_NAME"/* "$APP_ROOT/"
cp "$PROJECT_DIR/assets/pes-viewer.svg" "$PKG_ROOT/usr/share/icons/hicolor/scalable/apps/visualizador-pes.svg"
cp "$PROJECT_DIR/desktop/pes-viewer-mime.xml" "$PKG_ROOT/usr/share/mime/packages/visualizador-pes.xml"

sed "s#__VERSION__#$VERSION#g" "$PROJECT_DIR/debian/control" > "$PKG_ROOT/DEBIAN/control"
cp "$PROJECT_DIR/debian/postinst" "$PKG_ROOT/DEBIAN/postinst"
cp "$PROJECT_DIR/debian/postrm" "$PKG_ROOT/DEBIAN/postrm"
chmod 0755 "$PKG_ROOT/DEBIAN/postinst" "$PKG_ROOT/DEBIAN/postrm"

cat > "$PKG_ROOT/usr/bin/visualizador-pes" <<EOS
#!/usr/bin/env bash
set -euo pipefail
exec "/opt/$PKG_NAME/$APP_NAME" "\$@"
EOS
chmod 0755 "$PKG_ROOT/usr/bin/visualizador-pes"

cat > "$PKG_ROOT/usr/share/applications/visualizador-pes.desktop" <<EOS
[Desktop Entry]
Type=Application
Name=Visualizador PES
Comment=Abra e visualize arquivos de bordado PES
Exec=/usr/bin/visualizador-pes %f
Icon=visualizador-pes
Terminal=false
Categories=Graphics;
MimeType=application/x-pes-embroidery;
StartupNotify=true
EOS

if command -v desktop-file-validate >/dev/null 2>&1; then
  desktop-file-validate "$PKG_ROOT/usr/share/applications/visualizador-pes.desktop"
fi

mkdir -p "$DIST_DIR"
OUTPUT_DEB="$DIST_DIR/${PKG_NAME}_${VERSION}_${ARCH}.deb"
rm -f "$OUTPUT_DEB"
dpkg-deb -Zgzip -z1 --root-owner-group --build "$PKG_ROOT" "$OUTPUT_DEB"

echo
echo "Pacote .deb gerado em:"
echo "  $OUTPUT_DEB"
echo
echo "Para instalar:"
echo "  sudo apt install ./$(basename "$OUTPUT_DEB")"
