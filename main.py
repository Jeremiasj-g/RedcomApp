"""Punto de entrada de RedcomApp."""

import sys

from PySide6.QtWidgets import QApplication

from app.main_window import MainWindow
from app.ui.theme import aplicar_tema


def main() -> int:
    """Inicia la aplicación de escritorio."""
    app = QApplication(sys.argv)
    aplicar_tema(app)
    ventana = MainWindow()
    ventana.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
