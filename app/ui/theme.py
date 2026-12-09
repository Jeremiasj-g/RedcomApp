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
        QWidget#sidebar { background: #25272B; border-right: 1px solid #35383D; }
        QWidget#sidebar QLabel { color: #D6D9DF; }
        QWidget#sidebar QLabel[role="brand"] { color: #FFFFFF; }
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
        QPushButton[role="nav"] { background: #303338; color: #F4F5F7; text-align: left; border: 1px solid #484C53; font-weight: 500; }
        QPushButton[role="nav"]:hover { background: #41454C; }
        QPushButton[role="nav"]:checked { background: #9F253D; color: #FFFFFF; font-weight: 600; border-color: #C96C80; }
        QPushButton[role="nav"]:focus { border: 2px solid #245CB4; }
        QPushButton:disabled, QPushButton[role="primary"]:disabled { background: #E5E8ED; color: #687383; border-color: #D5DAE1; }
        QPushButton[role="nav"]:disabled { background: #292B30; color: #A8AFBA; border-color: #393C42; }
        QPushButton[role="success"] { background: #267044; color: white; border-color: #267044; }
        QPushButton[role="success"]:hover { background: #205B38; }
        QPushButton[role="pivot"] { background: #A94B0B; color: white; border-color: #A94B0B; }
        QPushButton[role="pivot"]:hover { background: #8C3D08; }
        QPushButton[role="billing"] { background: #245CB4; color: white; border-color: #245CB4; }
        QPushButton[role="billing"]:hover { background: #19488F; }
        QPushButton[role="success"]:disabled, QPushButton[role="pivot"]:disabled, QPushButton[role="billing"]:disabled { background: #E5E8ED; color: #687383; border-color: #D5DAE1; }
        QScrollArea, QTextEdit { background: #FFFFFF; border: 1px solid #D0D6DF; border-radius: 10px; }
        QTextEdit { background: #202226; color: #E5E9EF; padding: 10px; selection-background-color: #9F253D; font-family: Consolas; font-size: 13px; }
        QTextEdit:disabled { color: #C8CED7; }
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
