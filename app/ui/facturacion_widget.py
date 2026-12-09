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
        archivo, _ = QFileDialog.getOpenFileName(self, "Seleccionar archivo PivotGrid", "", "Excel Files (*.xlsx)")
        if not archivo:
            self.terminal.append("⏹ Selección de PivotGrid cancelada.")
            return
        try:
            self.terminal.append(f"📂 Procesando PivotGrid: {archivo}")
            datos = procesar_pivot_grid(archivo)
            if datos:
                self.archivos["pivot"] = archivo
                self.datos["pivot"] = datos
                self.terminal.append("✅ PivotGrid procesado correctamente.")
                self.refresh_lista_archivos()
            else:
                raise ValueError("El archivo no generó datos válidos.")
        except Exception as e:
            self.terminal.append(f"❌ Error al procesar PivotGrid:\n{str(e)}")
            QMessageBox.critical(self, "Error", "Ocurrió un error al procesar PivotGrid.")

    def abrir_facturacion(self):
        archivo, _ = QFileDialog.getOpenFileName(self, "Seleccionar archivo Facturación", "", "Excel Files (*.xlsx)")
        if not archivo:
            self.terminal.append("⏹ Selección de Facturación cancelada.")
            return
        try:
            self.terminal.append(f"📂 Procesando Facturación: {archivo}")
            datos = procesar_facturacion(archivo)
            if datos:
                self.archivos["facturacion"] = archivo
                self.datos["facturacion"] = datos
                self.terminal.append("✅ Facturación procesada correctamente.")
                self.refresh_lista_archivos()
            else:
                raise ValueError("El archivo no generó datos válidos.")
        except Exception as e:
            self.terminal.append(f"❌ Error al procesar Facturación:\n{str(e)}")
            QMessageBox.critical(self, "Error", "Ocurrió un error al procesar Facturación.")

    def procesar(self):
        if not self.datos.get("pivot") or not self.datos.get("facturacion"):
            self.terminal.append("❌ Primero debes cargar y procesar ambos archivos.")
            QMessageBox.critical(self, "Faltan archivos", "Debes cargar PivotGrid y Facturación antes de procesar.")
            return

        output_path, _ = QFileDialog.getSaveFileName(self, "Guardar reporte unificado como...", "", "Excel Files (*.xlsx)")
        if not output_path:
            self.terminal.append("⏹ Operación cancelada por el usuario.")
            return

        self.terminal.append("🔄 Generando reporte unificado...")

        datos_unificados, mensaje = generar_reporte_unificado(self.datos["pivot"], self.datos["facturacion"])

        if not datos_unificados:
            self.terminal.append(f"❌ Error al unificar datos:\n{mensaje}")
            QMessageBox.critical(self, "Error", "Hubo un problema al unificar los datos.")
            return

        self.terminal.append("📤 Exportando a archivo Excel...")

        # Estilo inicial de la barra (bloques grises)
        self.progress.setMaximum(1)
        self.progress.setValue(0)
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

        exito, mensaje_excel = exportar_a_excel(datos_unificados, output_path)
        self.progress.setValue(1)

        # Estilo final (verde) al completar
        self.progress.setStyleSheet("""
            QProgressBar {
                border: 1px solid #bbb;
                border-radius: 5px;
                background-color: #e0e0e0;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #4caf50;
                width: 10px;
                margin: 1px;
            }
        """)

        if exito:
            self.terminal.append(f"✅ Reporte guardado en:\n{mensaje_excel}")
            QMessageBox.information(self, "Éxito", "Reporte Excel generado correctamente.")
        else:
            self.terminal.append(f"❌ Error al exportar a Excel:\n{mensaje_excel}")
            QMessageBox.critical(self, "Error", "No se pudo guardar el archivo Excel.")
