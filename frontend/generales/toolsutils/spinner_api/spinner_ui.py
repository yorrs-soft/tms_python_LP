# -- SPINNER PARA CONSUMO DE API EN SEGUNDO PLANO -------------------
# -------------------------------------------------------------------

from PyQt5.QtCore import QObject, QSize, pyqtSignal
from PyQt5.QtGui import QMovie

from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv

class SpinnerUi(QObject):
    spinner_iniciado = pyqtSignal()
    spinner_detenido = pyqtSignal()

    def __init__(self, label_spinner, frame_spinner, ruta_gif, parent=None):
        super().__init__(parent)

        self.label_spinner = label_spinner
        self.frame = frame_spinner
        
        # 1. Configuramos el GIF internamente
        self.movie_api = QMovie(rtv(ruta_gif))
        self.movie_api.setScaledSize(QSize(50, 50))
        self.label_spinner.setMovie(self.movie_api)
        
        self.ocultar()

    def mostrar(self):
        """Muestra el GIF, el frame y arranca la animación"""
        self.frame.show()
        self.label_spinner.show()
        self.movie_api.start()

        # Emitimos la señal por si alguien está escuchando
        self.spinner_iniciado.emit()

    def ocultar(self):
        """Detiene la animación y oculta todo"""
        self.movie_api.stop()
        self.label_spinner.hide()
        self.frame.hide()

        self.spinner_detenido.emit()