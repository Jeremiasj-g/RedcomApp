"""Interfaz del módulo Procesador de Horarios."""

import os

from PySide6.QtCore import Qt
from PySide6.QtGui import QCursor, QIcon, QPixmap
from PySide6.QtWidgets import (
    QFileDialog, QHBoxLayout, QLabel, QMessageBox, QProgressBar, QPushButton,
    QScrollArea, QTextEdit, QVBoxLayout, QWidget,
)

from app.services.horarios import procesar_archivo_visitas
from app.utils.assets import ruta_recurso
from app.ui.worker import Worker, estilo_progreso

ruta_portada = ruta_recurso("portadaRedcomFull.jpg")
ruta_excel_icon = ruta_recurso("excel_icon.png")
ruta_trash_icon = ruta_recurso("trash_icon.png")


class ArchivoWidget(QWidget):
    def __init__(self, ruta_archivo, eliminar_callback):
        super().__init__()
        layout = QHBoxLayout()
        layout.setContentsMargins(5, 2, 5, 2)
        layout.setSpacing(10)

        icon_label = QLabel()
        icon_label.setPixmap(QPixmap(ruta_excel_icon).scaled(20, 20, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        layout.addWidget(icon_label)

        nombre_label = QLabel(os.path.basename(ruta_archivo))
        nombre_label.setStyleSheet("font-size: 14px;")
        layout.addWidget(nombre_label, 1)

        btn_eliminar = QPushButton()
        btn_eliminar.setIcon(QIcon(ruta_trash_icon))
        btn_eliminar.setCursor(QCursor(Qt.PointingHandCursor))
        btn_eliminar.setFixedSize(30, 30)
        btn_eliminar.setStyleSheet("QPushButton { border: none; } QPushButton:hover { background-color: #f0f0f0; border-radius: 6px; }")
        btn_eliminar.clicked.connect(eliminar_callback)
        layout.addWidget(btn_eliminar)

        self.setLayout(layout)


class ProcesadorHorariosWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.lista_archivos_rutas = []
        self.init_ui()
        self.restablecer_progreso()

    def init_ui(self):
        layout = QVBoxLayout(self)

        if os.path.exists(ruta_portada):
            portada = QLabel()
            portada.setPixmap(QPixmap(ruta_portada).scaledToWidth(780, Qt.SmoothTransformation))
            portada.setAlignment(Qt.AlignCenter)
            layout.addWidget(portada)

        self.lista_archivos = QVBoxLayout()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumHeight(160)
        contenedor = QWidget()
        contenedor.setLayout(self.lista_archivos)
        scroll.setWidget(contenedor)
        layout.addWidget(scroll)

        botones = QHBoxLayout()

        self.btn_agregar = QPushButton("Agregar archivos")
        self.btn_agregar.setCursor(QCursor(Qt.PointingHandCursor))
        self.btn_agregar.setStyleSheet("""
            QPushButton {
                background-color: #3a3a3a;
                color: white;
                border-radius: 4px;
                padding: 12px 20px;
            }
            QPushButton:hover {
                background-color: #4a4a4a;
            }
        """)
        self.btn_agregar.clicked.connect(self.seleccionar_archivos)
        botones.addWidget(self.btn_agregar)

        self.btn_procesar = QPushButton("Procesar")
        self.btn_procesar.setCursor(QCursor(Qt.PointingHandCursor))
        self.btn_procesar.setStyleSheet("""
            QPushButton {
                background-color: #58a76f;
                color: white;
                border-radius: 4px;
                padding: 12px 20px;
            }
            QPushButton:hover {
                background-color: #3a5a40;
            }
        """)
        self.btn_procesar.clicked.connect(self.procesar_archivos)
        botones.addWidget(self.btn_procesar)

        # NUEVO BOTÓN 🗑️ PARA LIMPIAR LISTA
        self.btn_limpiar_lista = QPushButton()
        self.btn_limpiar_lista.setIcon(QIcon(ruta_trash_icon))
        self.btn_limpiar_lista.setCursor(QCursor(Qt.PointingHandCursor))
        self.btn_limpiar_lista.setFixedSize(34, 34)
        self.btn_limpiar_lista.setStyleSheet("""
            QPushButton {
                background-color: #f5f5f5;
                border: 1px solid #ccc;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #e0e0e0;
            }
        """)
        self.btn_limpiar_lista.clicked.connect(self.limpiar_lista_archivos)
        botones.addWidget(self.btn_limpiar_lista)

        layout.addLayout(botones)

        self.progress = QProgressBar()
        self.progress.setTextVisible(True)
        self.progress.setAlignment(Qt.AlignCenter)
        self.progress.setStyleSheet("""
            QProgressBar {
                border: 1px solid #bbb;
                border-radius: 5px;
                background-color: #e0e0e0;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #a0a0a0;
                width: 10px;
                margin: 1px;
            }
        """)
        layout.addWidget(self.progress)

        self.consola = QTextEdit()
        self.consola.setReadOnly(True)
        self.consola.setStyleSheet("background-color: #1e1e1e; color: #dcdcdc;")
        layout.addWidget(self.consola)

    def limpiar_lista_archivos(self):
        if not self.lista_archivos_rutas:
            self.restablecer_progreso()
            QMessageBox.information(self, "Sin archivos", "No hay archivos para eliminar.")
            return

        respuesta = QMessageBox.question(
            self,
            "Confirmar eliminación",
            "¿Seguro que querés eliminar todos los archivos cargados?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if respuesta == QMessageBox.Yes:
            self.lista_archivos_rutas.clear()
            self.refresh_lista_archivos()
            self.restablecer_progreso()
            self.consola.append("🧹 Lista de archivos vaciada.")
        else:
            self.consola.append("❎ Cancelado: la lista no fue vaciada.")


    def seleccionar_archivos(self):
        archivos, _ = QFileDialog.getOpenFileNames(self, "Seleccioná archivos Excel", "", "Excel Files (*.xlsx)")
        if archivos:
            self.restablecer_progreso()
        for archivo in archivos:
            if archivo not in self.lista_archivos_rutas:
                self.lista_archivos_rutas.append(archivo)
                index = len(self.lista_archivos_rutas) - 1

                def eliminar(idx=index):
                    self.lista_archivos_rutas.pop(idx)
                    self.refresh_lista_archivos()

                widget = ArchivoWidget(archivo, eliminar)
                self.lista_archivos.addWidget(widget)

    def restablecer_progreso(self):
        self.progress.reset()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setFormat("%p%")
        self.progress.setStyleSheet(estilo_progreso())
        self.progress.update()

    def refresh_lista_archivos(self):
        self.restablecer_progreso()
        for i in reversed(range(self.lista_archivos.count())):
            widget = self.lista_archivos.itemAt(i).widget()
            if widget:
                widget.setParent(None)
        for idx, ruta in enumerate(self.lista_archivos_rutas):
            def eliminar(idx=idx):
                self.lista_archivos_rutas.pop(idx)
                self.refresh_lista_archivos()
            widget = ArchivoWidget(ruta, eliminar)
            self.lista_archivos.addWidget(widget)

    def procesar_archivos(self):
        if not self.lista_archivos_rutas:
            QMessageBox.warning(self, "Advertencia", "No hay archivos seleccionados.")
            return

        carpeta = QFileDialog.getExistingDirectory(self, "Seleccioná carpeta de salida")
        if not carpeta:
            return

        archivos = tuple(self.lista_archivos_rutas)
        self.progress.setRange(0, len(archivos))
        self.progress.setValue(0)
        self.progress.setStyleSheet(estilo_progreso())
        self.consola.append("Iniciando procesamiento...")
        self.setEnabled(False)

        def tarea(avance):
            errores = 0
            for i, archivo in enumerate(archivos, 1):
                try:
                    salida = procesar_archivo_visitas(archivo)
                    destino = os.path.join(carpeta, os.path.basename(salida))
                    os.replace(salida, destino)
                    mensaje = f"✅ Procesado: {os.path.basename(salida)}"
                except Exception as exc:
                    errores += 1
                    mensaje = f"❌ Error en {os.path.basename(archivo)}: {exc}"
                avance(i, mensaje)
            return errores

        self.worker = Worker(tarea, self)
        self.worker.avance.connect(self.actualizar_avance)
        self.worker.finished.connect(self.finalizar_proceso)
        self.worker.start()

    def actualizar_avance(self, valor, mensaje):
        self.progress.setValue(valor)
        self.consola.append(mensaje)

    def finalizar_proceso(self):
        error = self.worker.error
        errores = self.worker.resultado
        self.worker.deleteLater()
        self.setEnabled(True)
        if error or errores:
            self.progress.setStyleSheet(estilo_progreso("#d97706"))
            self.consola.append(f"⚠ Proceso con errores: {error or errores}")
        else:
            self.progress.setStyleSheet(estilo_progreso("#4caf50"))
            self.consola.append("✅ Proceso finalizado.")
