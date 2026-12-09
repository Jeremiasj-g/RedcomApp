"""Ventana principal y navegación de RedcomApp."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QCursor, QIcon
from PySide6.QtWidgets import (
    QHBoxLayout, QLabel, QMainWindow, QPushButton, QSizePolicy, QStackedWidget,
    QVBoxLayout, QWidget,
)

from app.ui.facturacion_widget import FacturacionWidget
from app.ui.procesador_horarios_widget import ProcesadorHorariosWidget
from app.utils.assets import ruta_recurso


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("RedcomApp")
        self.setMinimumSize(1000, 600)
        self.setWindowIcon(QIcon(ruta_recurso("LogoRedcom.ico")))

        central_widget = QWidget()
        main_layout = QHBoxLayout(central_widget)

        sidebar = QVBoxLayout()
        sidebar.setSpacing(10)
        sidebar.setAlignment(Qt.AlignTop)

        self.btn_horarios = QPushButton("  Procesador de Horarios")
        self.btn_horarios.setIcon(QIcon(ruta_recurso("horarios.png")))

        self.btn_facturacion = QPushButton("  Facturación y Cubo")
        self.btn_facturacion.setIcon(QIcon(ruta_recurso("facturacion.png")))

        self.btn_coberturas = QPushButton("  Cargar Coberturas")
        self.btn_coberturas.setIcon(QIcon(ruta_recurso("coberturas.png")))

        self.btn_otro = QPushButton("  Otro módulo")

        self.sidebar_buttons = [
            self.btn_horarios,
            self.btn_facturacion,
            self.btn_coberturas,
            self.btn_otro
        ]

        self.estilo_base = """
            QPushButton {
                background-color: #eeeeee;
                border: none;
                padding: 12px;
                font-size: 14px;
                text-align: left;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #dddddd;
            }
        """
        self.estilo_activo = """
            QPushButton {
                background-color: #cccccc;
                border: none;
                padding: 12px;
                font-size: 14px;
                text-align: left;
                border-radius: 6px;
                font-weight: bold;
            }
        """

        for btn in self.sidebar_buttons:
            btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            btn.setStyleSheet(self.estilo_base)
            btn.setCursor(QCursor(Qt.PointingHandCursor))
            sidebar.addWidget(btn)

        self.btn_horarios.clicked.connect(self.mostrar_horarios)
        self.btn_facturacion.clicked.connect(self.mostrar_facturacion)
        self.btn_coberturas.clicked.connect(self.mostrar_coberturas)
        self.btn_otro.clicked.connect(self.mostrar_otro)

        self.stack = QStackedWidget()
        self.horarios_widget = ProcesadorHorariosWidget()
        self.facturacion_widget = FacturacionWidget()
        self.coberturas_widget = QLabel("Módulo de carga de coberturas (pendiente)")
        self.coberturas_widget.setAlignment(Qt.AlignCenter)
        self.otro_widget = QLabel("Otro módulo (pendiente)")
        self.otro_widget.setAlignment(Qt.AlignCenter)

        self.stack.addWidget(self.horarios_widget)
        self.stack.addWidget(self.facturacion_widget)
        self.stack.addWidget(self.coberturas_widget)
        self.stack.addWidget(self.otro_widget)

        sidebar_container = QWidget()
        sidebar_container.setLayout(sidebar)
        sidebar_container.setFixedWidth(240)

        main_layout.addWidget(sidebar_container)
        main_layout.addWidget(self.stack)
        self.setCentralWidget(central_widget)

        self.mostrar_horarios()

    def closeEvent(self, event):
        for widget in (self.horarios_widget, self.facturacion_widget):
            worker = getattr(widget, "worker", None)
            if worker is not None and not widget.isEnabled():
                event.ignore()
                return
        super().closeEvent(event)

    def resetear_estilos_sidebar(self):
        for btn in self.sidebar_buttons:
            btn.setStyleSheet(self.estilo_base)

    def mostrar_horarios(self):
        self.stack.setCurrentWidget(self.horarios_widget)
        self.resetear_estilos_sidebar()
        self.btn_horarios.setStyleSheet(self.estilo_activo)

    def mostrar_facturacion(self):
        self.stack.setCurrentWidget(self.facturacion_widget)
        self.resetear_estilos_sidebar()
        self.btn_facturacion.setStyleSheet(self.estilo_activo)

    def mostrar_coberturas(self):
        self.stack.setCurrentWidget(self.coberturas_widget)
        self.resetear_estilos_sidebar()
        self.btn_coberturas.setStyleSheet(self.estilo_activo)

    def mostrar_otro(self):
        self.stack.setCurrentWidget(self.otro_widget)
        self.resetear_estilos_sidebar()
        self.btn_otro.setStyleSheet(self.estilo_activo)
