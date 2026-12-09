"""Trabajo en segundo plano y estilos compartidos de progreso."""
from PySide6.QtCore import QObject, QThread, Signal, Slot

def estilo_progreso(color="#a0a0a0"):
    color = {"#a0a0a0": "#B9C4D2", "#4caf50": "#9BD8B4", "#d97706": "#F3C58B"}.get(color, color)
    return f"""
        QProgressBar {{ border: 1px solid #AAB3C0; border-radius: 7px;
            background: #E5E8ED; color: #202631; text-align: center;
            min-height: 24px; font-weight: 600; }}
        QProgressBar::chunk {{ background: {color}; border-radius: 2px; width: 10px; margin: 1px; }}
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
