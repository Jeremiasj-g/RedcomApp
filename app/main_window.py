"""Ventana principal y navegación."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QLabel, QHBoxLayout, QVBoxLayout, QMainWindow, QPushButton, QStackedWidget, QWidget, QButtonGroup
from app.ui.facturacion_widget import FacturacionWidget
from app.ui.clientes_compradores_widget import ClientesCompradoresWidget
from app.ui.procesador_horarios_widget import ProcesadorHorariosWidget
from app.ui.theme import etiqueta
from app.utils.assets import ruta_recurso

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("RedcomApp")
        self.setWindowIcon(QIcon(ruta_recurso("LogoRedcom.ico")))
        self.setMinimumSize(860, 580)
        self.resize(1120, 760)
        central = QWidget()
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setAttribute(Qt.WA_StyledBackground, True)
        sidebar.setFixedWidth(230)
        nav = QVBoxLayout(sidebar)
        nav.setContentsMargins(16, 28, 16, 20)
        nav.setSpacing(8)
        logo = QLabel()
        logo.setPixmap(QPixmap(ruta_recurso("LogoRedcom.ico")).scaled(32, 32, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        logo.setAccessibleName("Logo Redcom")
        marca = QHBoxLayout()
        marca.addWidget(logo)
        marca.addWidget(etiqueta("RedcomApp", "brand"), 1)
        nav.addLayout(marca)
        nav.addSpacing(24)
        nav.addWidget(etiqueta("HERRAMIENTAS", "muted"))
        self.stack = QStackedWidget()
        self.horarios_widget = ProcesadorHorariosWidget()
        self.facturacion_widget = FacturacionWidget()
        self.clientes_widget = ClientesCompradoresWidget()
        self.group = QButtonGroup(self)
        for i, (nombre, widget) in enumerate((
            ("Procesador de horarios", self.horarios_widget),
            ("Facturación y cubo", self.facturacion_widget),
            ("Clientes compradores", self.clientes_widget),
        )):
            boton = QPushButton(nombre)
            boton.setProperty("role", "nav")
            boton.setCheckable(True)
            boton.setCursor(Qt.PointingHandCursor)
            self.group.addButton(boton, i)
            nav.addWidget(boton)
            self.stack.addWidget(widget)
        nav.addSpacing(16)
        nav.addWidget(etiqueta("PRÓXIMAMENTE", "muted"))
        for nombre in ("Cargar coberturas", "Otro módulo"):
            boton = QPushButton(nombre)
            boton.setProperty("role", "nav")
            boton.setEnabled(False)
            nav.addWidget(boton)
        nav.addStretch()
        nav.addWidget(etiqueta("Redcom · Herramientas comerciales", "muted"))
        self.group.idClicked.connect(self.stack.setCurrentIndex)
        self.group.button(0).setChecked(True)
        layout.addWidget(sidebar)
        layout.addWidget(self.stack, 1)
        self.setCentralWidget(central)

    def closeEvent(self, event):
        for widget in (self.horarios_widget, self.facturacion_widget, self.clientes_widget):
            worker = getattr(widget, "worker", None)
            if worker is not None and not widget.isEnabled():
                event.ignore()
                return
        super().closeEvent(event)

