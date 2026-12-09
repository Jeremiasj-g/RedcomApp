"""Fila de archivo reutilizable y accesible."""
import os
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton, QSizePolicy

class ArchivoWidget(QWidget):
    def __init__(self, ruta_archivo, eliminar_callback):
        super().__init__()
        self.setProperty("role", "file")
        self.setAttribute(Qt.WA_StyledBackground, True)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 6, 8, 6)
        tipo = QLabel("XLSX")
        tipo.setStyleSheet("color: #17643E; font-weight: 700;")
        layout.addWidget(tipo)
        nombre = QLabel(os.path.basename(ruta_archivo))
        nombre.setWordWrap(True)
        nombre.setToolTip(ruta_archivo)
        nombre.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        layout.addWidget(nombre, 1)
        boton = QPushButton("Quitar")
        boton.setProperty("role", "danger")
        boton.setAccessibleName("Quitar " + os.path.basename(ruta_archivo))
        boton.setCursor(Qt.PointingHandCursor)
        boton.clicked.connect(eliminar_callback)
        layout.addWidget(boton)
