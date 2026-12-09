"""Interfaz del módulo Facturación y Cubo."""

import os

from PySide6.QtCore import Qt
from PySide6.QtGui import QCursor, QIcon, QPixmap
from PySide6.QtWidgets import (
    QFileDialog, QHBoxLayout, QLabel, QMessageBox, QProgressBar, QPushButton,
    QScrollArea, QTextEdit, QVBoxLayout, QWidget,
)

from app.services.excel_exporter import exportar_a_excel
from app.services.facturacion import procesar_archivo as procesar_facturacion
from app.services.pivot_grid import procesar_archivo as procesar_pivot_grid
from app.services.reporte_unificado import generar_reporte_unificado
from app.utils.assets import ruta_recurso
from app.ui.worker import Worker, estilo_progreso

ruta_excel_icon = ruta_recurso("excel_icon.png")
ruta_trash_icon = ruta_recurso("trash_icon.png")


from app.ui.file_row import ArchivoWidget
from app.ui.theme import etiqueta


class FacturacionWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.archivos = {"pivot": None, "facturacion": None}
        self.datos = {"pivot": None, "facturacion": None}
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 24)
        layout.setSpacing(14)
        layout.addWidget(etiqueta("Facturación y cubo", "heading"))
        layout.addWidget(etiqueta("Reportes de origen", "section"))
        self.estado_archivos = etiqueta("0 de 2 reportes cargados", "muted")
        layout.addWidget(self.estado_archivos)
        self.archivos_layout = QVBoxLayout()
        self.archivos_layout.setContentsMargins(10, 10, 10, 10)
        self.archivos_layout.setAlignment(Qt.AlignTop)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumHeight(130)
        contenedor = QWidget()
        contenedor.setLayout(self.archivos_layout)
        scroll.setWidget(contenedor)
        layout.addWidget(scroll, 2)
        botones = QHBoxLayout()
        self.btn_pivot = QPushButton("Cargar PivotGrid")
        self.btn_pivot.setProperty("role", "pivot")
        self.btn_pivot.clicked.connect(self.abrir_pivotgrid)
        self.btn_facturacion = QPushButton("Cargar Facturación")
        self.btn_facturacion.setProperty("role", "billing")
        self.btn_facturacion.clicked.connect(self.abrir_facturacion)
        self.btn_procesar = QPushButton("Unificar y exportar")
        self.btn_procesar.setProperty("role", "primary")
        self.btn_procesar.clicked.connect(self.procesar)
        for boton in (self.btn_pivot, self.btn_facturacion, self.btn_procesar):
            boton.setCursor(Qt.PointingHandCursor)
            botones.addWidget(boton)
        layout.addLayout(botones)
        layout.addWidget(etiqueta("Progreso", "section"))
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setStyleSheet(estilo_progreso())
        self.progress.setAccessibleName("Progreso de facturación")
        layout.addWidget(self.progress)
        layout.addWidget(etiqueta("Actividad", "section"))
        self.terminal = QTextEdit()
        self.terminal.setReadOnly(True)
        self.terminal.setAccessibleName("Registro de actividad de facturación")
        self.terminal.setPlaceholderText("Los resultados de la importación y exportación aparecerán aquí.")
        layout.addWidget(self.terminal, 3)

    def agregar_archivo_preview(self, tipo, ruta):
        def eliminar():
            self.archivos[tipo] = None
            self.datos[tipo] = None
            self.refresh_lista_archivos()
            self.progress.setRange(0, 100)
            self.progress.setValue(0)
            self.progress.setStyleSheet(estilo_progreso())

        widget = ArchivoWidget(ruta, eliminar)
        widget.setObjectName(tipo)
        self.archivos_layout.addWidget(widget)

    def refresh_lista_archivos(self):
        cantidad = sum(bool(ruta) for ruta in self.archivos.values())
        self.estado_archivos.setText(f"{cantidad} de 2 reportes cargados")
        for i in reversed(range(self.archivos_layout.count())):
            widget = self.archivos_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)
        for tipo in ("facturacion", "pivot"):
            ruta = self.archivos.get(tipo)
            if ruta:
                self.agregar_archivo_preview(tipo, ruta)

    def abrir_pivotgrid(self):
        self.cargar("pivot", "PivotGrid", procesar_pivot_grid)

    def abrir_facturacion(self):
        self.cargar("facturacion", "Facturación", procesar_facturacion)

    def cargar(self, tipo, nombre, procesador):
        archivo, _ = QFileDialog.getOpenFileName(self, f"Seleccionar archivo {nombre}", "", "Excel Files (*.xlsx)")
        if not archivo:
            return
        self.terminal.append(f"📂 Procesando {nombre}: {archivo}")
        self.operacion = (tipo, archivo)
        self.iniciar_worker(lambda avance: procesador(archivo), 0)

    def iniciar_worker(self, tarea, total):
        self.progress.setRange(0, total)
        self.progress.setValue(0)
        self.progress.setStyleSheet(estilo_progreso())
        self.setEnabled(False)
        self.worker = Worker(tarea, self)
        self.worker.avance.connect(self.actualizar_avance)
        self.worker.finished.connect(self.finalizar_worker)
        self.worker.start()

    def actualizar_avance(self, valor, mensaje):
        self.progress.setValue(valor)
        self.terminal.append(mensaje)

    def finalizar_worker(self):
        error = self.worker.error
        resultado = self.worker.resultado
        self.worker.deleteLater()
        self.setEnabled(True)
        self.progress.setRange(0, 100)
        if error or not resultado:
            self.progress.setValue(0)
            self.progress.setStyleSheet(estilo_progreso("#d97706"))
            mensaje = error or "El archivo no generó datos válidos."
            self.terminal.append(f"❌ {mensaje}")
            QMessageBox.critical(self, "Error", mensaje)
            return
        self.progress.setValue(100)
        self.progress.setStyleSheet(estilo_progreso("#4caf50"))
        if self.operacion is not None:
            tipo, archivo = self.operacion
            self.archivos[tipo] = archivo
            self.datos[tipo] = resultado
            self.refresh_lista_archivos()
            self.terminal.append("✅ Archivo procesado correctamente.")
        else:
            self.terminal.append(f"✅ Reporte guardado en: {resultado}")
            QMessageBox.information(self, "Éxito", "Reporte Excel generado correctamente.")

    def procesar(self):
        if not self.datos.get("pivot") or not self.datos.get("facturacion"):
            QMessageBox.warning(self, "Faltan archivos", "Debes cargar ambos reportes.")
            return
        output_path, _ = QFileDialog.getSaveFileName(self, "Guardar reporte unificado como...", "", "Excel Files (*.xlsx)")
        if not output_path:
            return
        if not output_path.lower().endswith(".xlsx"):
            output_path += ".xlsx"
        pivot, fact = self.datos["pivot"], self.datos["facturacion"]
        self.operacion = None

        def tarea(avance):
            avance(0, "🔄 Generando reporte unificado...")
            datos, mensaje = generar_reporte_unificado(pivot, fact)
            if not datos:
                raise ValueError(mensaje)
            avance(1, "📤 Exportando a archivo Excel...")
            exito, mensaje = exportar_a_excel(datos, output_path)
            if not exito:
                raise ValueError(mensaje)
            avance(2, "Exportación completada.")
            return mensaje

        self.iniciar_worker(tarea, 2)
