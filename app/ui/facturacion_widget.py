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


class ArchivoWidget(QWidget):
    def __init__(self, ruta_archivo, eliminar_callback):
        super().__init__()
        layout = QHBoxLayout()
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(10)
        layout.setAlignment(Qt.AlignLeft)

        icon_label = QLabel()
        icon_label.setPixmap(QPixmap(ruta_excel_icon).scaled(20, 20, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        layout.addWidget(icon_label)

        nombre_label = QLabel(os.path.basename(ruta_archivo))
        nombre_label.setStyleSheet("font-size: 14px;")
        layout.addWidget(nombre_label)

        layout.addStretch(1)

        btn_eliminar = QPushButton()
        btn_eliminar.setIcon(QIcon(ruta_trash_icon))
        btn_eliminar.setCursor(QCursor(Qt.PointingHandCursor))
        btn_eliminar.setFixedSize(24, 24)
        btn_eliminar.setStyleSheet("QPushButton { border: none; } QPushButton:hover { background-color: #eee; border-radius: 6px; }")
        btn_eliminar.clicked.connect(eliminar_callback)
        layout.addWidget(btn_eliminar)

        self.setLayout(layout)
        self.setStyleSheet("background-color: #f2f2f2; border-radius: 6px;")


class FacturacionWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.archivos = {"pivot": None, "facturacion": None}
        self.datos = {"pivot": None, "facturacion": None}
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignTop)

        self.label = QLabel("Gestión de Reportes de Facturación")
        self.label.setStyleSheet("font-size: 24px; font-weight: semi-bold; margin-bottom: 10px;")
        layout.addWidget(self.label)

        contenedor = QHBoxLayout()

        self.archivos_layout = QVBoxLayout()
        self.archivos_layout.setSpacing(10)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        contenedor_scroll = QWidget()
        contenedor_scroll.setLayout(self.archivos_layout)
        scroll_area.setWidget(contenedor_scroll)

        contenedor.addWidget(scroll_area, 1)

        panel_derecho = QVBoxLayout()

        self.btn_pivot = QPushButton("Cargar PivotGrid")
        self.configurar_boton(self.btn_pivot, "#f87c1d", "#f89345")
        self.btn_pivot.clicked.connect(self.abrir_pivotgrid)
        panel_derecho.addWidget(self.btn_pivot)

        self.btn_facturacion = QPushButton("Cargar Facturación")
        self.configurar_boton(self.btn_facturacion, "#3585f1", "#5c9ef5")
        self.btn_facturacion.clicked.connect(self.abrir_facturacion)
        panel_derecho.addWidget(self.btn_facturacion)

        self.btn_procesar = QPushButton("Procesar")
        self.configurar_boton(self.btn_procesar, "#3a3a3a", "#4a4a4a")
        self.btn_procesar.clicked.connect(self.procesar)
        panel_derecho.addWidget(self.btn_procesar)

        self.progress = QProgressBar()
        self.progress.setTextVisible(True)
        self.progress.setAlignment(Qt.AlignCenter)
        self.progress.setStyleSheet("""
            QProgressBar {
                border: 1px solid #ccc;
                border-radius: 6px;
                background-color: #f0f0f0;
                font-weight: bold;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0077b6, stop:1 #00b4d8);
                border-radius: 6px;
            }
        """)
        panel_derecho.addWidget(self.progress)
        panel_derecho.addStretch()
        contenedor.addLayout(panel_derecho, 1)
        layout.addLayout(contenedor)

        self.terminal = QTextEdit()
        self.terminal.setReadOnly(True)
        self.terminal.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #00ff90;
                font-family: Consolas, monospace;
                font-size: 13px;
                padding: 10px;
                border-radius: 8px;
            }
        """)
        layout.addWidget(self.terminal, stretch=1)

    def configurar_boton(self, boton, color_fondo, color_hover):
        boton.setCursor(QCursor(Qt.PointingHandCursor))
        boton.setStyleSheet(f"""
            QPushButton {{
                background-color: {color_fondo};
                color: white;
                border-radius: 6px;
                padding: 12px 20px;
            }}
            QPushButton:hover {{
                background-color: {color_hover};
            }}
        """)

    def agregar_archivo_preview(self, tipo, ruta):
        def eliminar():
            self.archivos[tipo] = None
            self.datos[tipo] = None
            self.refresh_lista_archivos()

        widget = ArchivoWidget(ruta, eliminar)
        widget.setObjectName(tipo)
        self.archivos_layout.addWidget(widget)

    def refresh_lista_archivos(self):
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
