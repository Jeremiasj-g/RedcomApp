"""Sistema visual centralizado de RedcomApp."""
from PySide6.QtGui import QColor, QPalette, QFont

def aplicar_tema(app):
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 10))
    palette = QPalette()
    for role, color in {
        QPalette.Window: "#F5F6F8", QPalette.WindowText: "#202631",
        QPalette.Base: "#FFFFFF", QPalette.AlternateBase: "#F5F6F8",
        QPalette.Text: "#202631", QPalette.Button: "#FFFFFF",
        QPalette.ButtonText: "#202631", QPalette.Highlight: "#9F253D",
        QPalette.HighlightedText: "#FFFFFF", QPalette.PlaceholderText: "#626D7C",
    }.items():
        palette.setColor(role, QColor(color))
    palette.setColor(QPalette.Disabled, QPalette.Text, QColor("#687383"))
    palette.setColor(QPalette.Disabled, QPalette.ButtonText, QColor("#687383"))
    app.setPalette(palette)
    app.setStyleSheet("""
        QWidget { color: #202631; }
        QMainWindow, QDialog { background: #F5F6F8; }
        QWidget#sidebar { background: #FFFFFF; border-right: 1px solid #DDE1E7; }
        QLabel[role="brand"] { font-size: 23px; font-weight: 700; color: #9F253D; }
        QLabel[role="heading"] { font-size: 27px; font-weight: 600; }
        QLabel[role="section"] { font-size: 15px; font-weight: 600; }
        QLabel[role="muted"] { color: #596575; }
        QPushButton { background: #FFFFFF; color: #202631; border: 1px solid #AAB3C0;
            border-radius: 8px; padding: 10px 16px; min-height: 20px; font-weight: 600; }
        QPushButton:hover { background: #EDF0F4; }
        QPushButton:pressed { background: #E0E5EB; }
        QPushButton:focus { border: 2px solid #245CB4; padding: 9px 15px; }
        QPushButton[role="primary"] { background: #9F253D; color: white; border-color: #9F253D; }
        QPushButton[role="primary"]:hover { background: #831D32; }
        QPushButton[role="danger"] { color: #9F253D; }
        QPushButton[role="nav"] { text-align: left; border: 1px solid transparent; font-weight: 500; }
        QPushButton[role="nav"]:checked { background: #F8E8EC; color: #8B2036; font-weight: 600; border-color: #E9C5CF; }
        QPushButton[role="nav"]:focus { border: 2px solid #245CB4; }
        QPushButton:disabled, QPushButton[role="primary"]:disabled { background: #E5E8ED; color: #687383; border-color: #D5DAE1; }
        QScrollArea, QTextEdit { background: #FFFFFF; border: 1px solid #D0D6DF; border-radius: 10px; }
        QTextEdit { padding: 10px; selection-background-color: #9F253D; }
        QScrollArea:focus, QTextEdit:focus { border: 2px solid #245CB4; }
        QWidget[role="file"] { background: #F5F6F8; border-radius: 8px; }
        QScrollBar:vertical { background: #F5F6F8; width: 12px; margin: 0; }
        QScrollBar::handle:vertical { background: #AAB3C0; border-radius: 5px; min-height: 28px; }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        QToolTip { background: #202631; color: white; border: 0; padding: 6px; }
    """)

def etiqueta(texto, role):
    from PySide6.QtWidgets import QLabel
    label = QLabel(texto)
    label.setProperty("role", role)
    label.setWordWrap(True)
    return label
