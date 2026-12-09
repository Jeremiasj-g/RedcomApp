"""Interfaz del módulo Procesador de Horarios."""

import os

from PySide6.QtCore import Qt
from PySide6.QtGui import QCursor, QIcon, QPixmap
from PySide6.QtWidgets import (
    QFileDialog, QHBoxLayout, QLabel, QMessageBox, QProgressBar, QPushButton,
    QScrollArea, QTextEdit, QVBoxLayout, QWidget, QSizePolicy,
)

from app.services.horarios import procesar_archivo_visitas
from app.utils.assets import ruta_recurso
from app.ui.worker import Worker, estilo_progreso

ruta_portada = ruta_recurso("portadaRedcomFull.jpg")
ruta_excel_icon = ruta_recurso("excel_icon.png")
ruta_trash_icon = ruta_recurso("trash_icon.png")


from app.ui.file_row import ArchivoWidget
from app.ui.theme import etiqueta


class ProcesadorHorariosWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.lista_archivos_rutas = []
        self.init_ui()
        self.restablecer_progreso()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 24)
        layout.setSpacing(14)
        layout.addWidget(etiqueta("Procesador de horarios", "heading"))
        portada = QLabel()
        pixmap = QPixmap(ruta_portada)
        if not pixmap.isNull():
            portada.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
            portada.setFixedHeight(150)
            portada.setPixmap(pixmap)
            portada.setScaledContents(True)
            portada.setAlignment(Qt.AlignCenter)
            portada.setAccessibleName("Redcom, generando vínculos")
            layout.addWidget(portada)
        layout.addWidget(etiqueta("Archivos de visitas", "section"))
        self.estado_archivos = etiqueta("Ningún archivo seleccionado · Excel (.xlsx)", "muted")
        layout.addWidget(self.estado_archivos)
        self.lista_archivos = QVBoxLayout()
        self.lista_archivos.setContentsMargins(10, 10, 10, 10)
        self.lista_archivos.setAlignment(Qt.AlignTop)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumHeight(130)
        contenedor = QWidget()
        contenedor.setLayout(self.lista_archivos)
        scroll.setWidget(contenedor)
        layout.addWidget(scroll, 2)
        botones = QHBoxLayout()
        self.btn_agregar = QPushButton("Agregar archivos")
        self.btn_agregar.clicked.connect(self.seleccionar_archivos)
        self.btn_procesar = QPushButton("Procesar horarios")
        self.btn_procesar.setProperty("role", "success")
        self.btn_procesar.clicked.connect(self.procesar_archivos)
        self.btn_limpiar_lista = QPushButton("Vaciar lista")
        self.btn_limpiar_lista.setProperty("role", "danger")
        self.btn_limpiar_lista.clicked.connect(self.limpiar_lista_archivos)
        for boton in (self.btn_agregar, self.btn_limpiar_lista, self.btn_procesar):
            boton.setCursor(Qt.PointingHandCursor)
            botones.addWidget(boton)
        layout.addLayout(botones)
        layout.addWidget(etiqueta("Progreso", "section"))
        self.progress = QProgressBar()
        self.progress.setAccessibleName("Progreso de procesamiento de horarios")
        layout.addWidget(self.progress)
        layout.addWidget(etiqueta("Actividad", "section"))
        self.consola = QTextEdit()
        self.consola.setReadOnly(True)
        self.consola.setAccessibleName("Registro de actividad de horarios")
        self.consola.setPlaceholderText("Los resultados del procesamiento aparecerán aquí.")
        layout.addWidget(self.consola, 3)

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
        nuevos = [a for a in archivos if a not in self.lista_archivos_rutas]
        if nuevos:
            self.lista_archivos_rutas.extend(nuevos)
            self.refresh_lista_archivos()

    def restablecer_progreso(self):
        self.progress.reset()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setFormat("%p%")
        self.progress.setStyleSheet(estilo_progreso())
        self.progress.update()

    def refresh_lista_archivos(self):
        self.restablecer_progreso()
        cantidad = len(self.lista_archivos_rutas)
        self.estado_archivos.setText(f"{cantidad} archivo(s) seleccionado(s)" if cantidad else "Ningún archivo seleccionado · Excel (.xlsx)")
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
