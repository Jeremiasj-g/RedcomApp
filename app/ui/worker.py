"""Trabajo en segundo plano y estilos compartidos de progreso."""
from PySide6.QtCore import QObject, QThread, Signal, Slot

def estilo_progreso(color="#a0a0a0"):
    return f"""
        QProgressBar {{ border: 1px solid #bbb; border-radius: 5px;
            background-color: #e0e0e0; text-align: center; }}
        QProgressBar::chunk {{ background-color: {color}; width: 10px; margin: 1px; }}
    """

class Worker(QThread):
    avance = Signal(int, str)
    def __init__(self, tarea, parent=None):
        super().__init__(parent)
        self.tarea = tarea
        self.resultado = None
        self.error = None

    def run(self):
        try:
            self.resultado = self.tarea(self.avance.emit)
        except Exception as exc:
            self.error = str(exc)
