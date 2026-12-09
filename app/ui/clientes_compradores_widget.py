"""Primera etapa del módulo Clientes compradores."""
import os
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QFileDialog,
    QToolButton, QMenu, QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView, QProgressBar, QMessageBox)
from PySide6.QtGui import QAction
from app.ui.theme import etiqueta
from app.ui.worker import Worker, estilo_progreso
from app.services.clientes_compradores import importar_reporte, marcas_detectadas, marca_predeterminada, resumen_sucursales

class ClientesCompradoresWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.datos = None
        self.worker = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 24)
        layout.setSpacing(14)
        layout.addWidget(etiqueta("Clientes compradores", "heading"))
        self.archivo = etiqueta("Ningún reporte seleccionado", "muted")
        layout.addWidget(self.archivo)
        fila = QHBoxLayout()
        self.cargar = QPushButton("Importar reporte Excel")
        self.cargar.setProperty("role", "primary")
        self.cargar.clicked.connect(self.importar)
        fila.addWidget(self.cargar)
        self.quitar = QPushButton("Quitar reporte")
        self.quitar.setProperty("role", "danger")
        self.quitar.clicked.connect(self.limpiar)
        self.quitar.setEnabled(False)
        fila.addWidget(self.quitar)
        layout.addLayout(fila)
        self.progreso = QProgressBar()
        self.progreso.setStyleSheet(estilo_progreso())
        self.progreso.setRange(0, 100)
        self.progreso.setValue(0)
        layout.addWidget(self.progreso)
        layout.addWidget(etiqueta("Marcas detectadas", "section"))
        self.selector = QToolButton()
        self.selector.setText("Marcas detectadas")
        self.selector.setAccessibleName("Marcas detectadas, selección múltiple")
        self.selector.setPopupMode(QToolButton.InstantPopup)
        self.selector.setStyleSheet("QToolButton { background: white; border: 1px solid #AAB3C0; border-radius: 8px; padding: 10px; } QToolButton:focus { border: 2px solid #245CB4; }")
        self.menu = QMenu(self.selector)
        self.selector.setMenu(self.menu)
        self.selector.setEnabled(False)
        layout.addWidget(self.selector)
        self.estado = etiqueta("Importá un reporte para detectar sucursales y marcas.", "muted")
        layout.addWidget(self.estado)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs, 1)

    def importar(self):
        ruta, _ = QFileDialog.getOpenFileName(self, "Importar reporte", "", "Excel (*.xlsx *.xlsm)")
        if not ruta:
            return
        self.limpiar()
        self.ruta = ruta
        self.archivo.setText(os.path.basename(ruta))
        self.progreso.setRange(0, 0)
        self.setEnabled(False)
        self.worker = Worker(lambda avance: importar_reporte(ruta), self)
        self.worker.finished.connect(self.finalizar)
        self.worker.start()

    def finalizar(self):
        error, datos = self.worker.error, self.worker.resultado
        self.worker.deleteLater()
        self.worker = None
        self.setEnabled(True)
        self.progreso.setRange(0, 100)
        if error:
            self.limpiar()
            QMessageBox.critical(self, "Error de importación", error)
            return
        self.datos = datos
        self.progreso.setValue(100)
        self.progreso.setStyleSheet(estilo_progreso("#4caf50"))
        for marca in marcas_detectadas(datos):
            accion = QAction(marca, self.menu)
            accion.setCheckable(True)
            accion.setChecked(marca_predeterminada(marca))
            accion.toggled.connect(self.actualizar)
            self.menu.addAction(accion)
        self.selector.setEnabled(True)
        self.quitar.setEnabled(True)
        self.actualizar()

    def limpiar(self):
        self.datos = None
        self.menu.clear()
        self.tabs.clear()
        self.selector.setText("Marcas detectadas")
        self.selector.setEnabled(False)
        self.quitar.setEnabled(False)
        self.archivo.setText("Ningún reporte seleccionado")
        self.estado.setText("Importá un reporte para detectar sucursales y marcas.")
        self.progreso.setRange(0, 100)
        self.progreso.setValue(0)
        self.progreso.setStyleSheet(estilo_progreso())

    def actualizar(self):
        if self.datos is None:
            return
        marcas = [a.text() for a in self.menu.actions() if a.isChecked()]
        self.selector.setText(f"Marcas detectadas ({len(marcas)} seleccionadas)")
        self.selector.setToolTip(", ".join(marcas))
        resumen = resumen_sucursales(self.datos, marcas)
        sucursales = sorted(self.datos["Sucursal"].unique())
        anterior = self.tabs.tabText(self.tabs.currentIndex())
        while self.tabs.count():
            widget = self.tabs.widget(0)
            self.tabs.removeTab(0)
            widget.deleteLater()
        for suc in sucursales:
            filas = [(marca, int(resumen.get((suc, marca), 0))) for marca in marcas]
            tabla = QTableWidget(len(filas), 2)
            tabla.setHorizontalHeaderLabels(["Marca", "Filas del reporte"])
            tabla.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
            tabla.setEditTriggers(QTableWidget.NoEditTriggers)
            tabla.setAlternatingRowColors(True)
            for i, (marca, cantidad) in enumerate(filas):
                tabla.setItem(i, 0, QTableWidgetItem(marca))
                item = QTableWidgetItem(str(cantidad))
                item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                tabla.setItem(i, 1, item)
            self.tabs.addTab(tabla, suc)
        if anterior in sucursales:
            self.tabs.setCurrentIndex(sucursales.index(anterior))
        self.estado.setText(f"{len(sucursales)} sucursales · {len(marcas)} marcas seleccionadas · {int(resumen.sum())} filas filtradas. Aún no se calculan clientes calificados.")
