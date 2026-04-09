from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import QSize
from PySide6.QtGui import QGuiApplication

PROJECT_DIR = Path(__file__).resolve().parents[1]
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from file import load_pes_document, render_document_pixmap


def main() -> int:
    if len(sys.argv) < 3:
        print("Uso: pes_thumbnailer.py <entrada.pes> <saida.png> [tamanho]", file=sys.stderr)
        return 1

    input_path = Path(sys.argv[1]).expanduser().resolve()
    output_path = Path(sys.argv[2]).expanduser().resolve()
    size = 256

    if len(sys.argv) >= 4:
        try:
            size = max(32, min(int(sys.argv[3]), 1024))
        except ValueError:
            size = 256

    app = QGuiApplication.instance() or QGuiApplication(sys.argv)

    document = load_pes_document(input_path)
    pixmap = render_document_pixmap(document, QSize(size, size))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if not pixmap.save(str(output_path), "PNG"):
        print(f"Falha ao salvar miniatura em {output_path}", file=sys.stderr)
        return 1

    app.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
