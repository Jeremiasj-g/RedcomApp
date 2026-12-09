"""Fila de archivo reutilizable y accesible."""
import os
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QIcon
from app.utils.assets import ruta_recurso
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton, QSizePolicy

class ArchivoWidget(QWidget):
    def __init__(self, ruta_archivo, eliminar_callback):
        super().__init__()
        self.setProperty("role", "file")
        self.setAttribute(Qt.WA_StyledBackground, True)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 6, 8, 6)
        tipo = QLabel()
        tipo.setPixmap(QPixmap(ruta_recurso("excel_icon.png")).scaled(24, 24, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        tipo.setAccessibleName("Archivo Excel")
        layout.addWidget(tipo)
        nombre = QLabel(os.path.basename(ruta_archivo))
        nombre.setWordWrap(True)
        nombre.setToolTip(ruta_archivo)
        nombre.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        layout.addWidget(nombre, 1)
        boton = QPushButton("Quitar")
        boton.setIcon(QIcon(ruta_recurso("trash_icon.png")))
        boton.setProperty("role", "danger")
        boton.setAccessibleName("Quitar " + os.path.basename(ruta_archivo))
        boton.setCursor(Qt.PointingHandCursor)
        boton.clicked.connect(eliminar_callback)
        layout.addWidget(boton)
