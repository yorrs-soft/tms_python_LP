from PyQt5.QtWidgets import QDialog

from generales.toolsutils.spinner_api.spinner_ui import SpinnerUi


class DialogoBase(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.controlador_spinner = None 
        
    def configurar_spinner(self, label_spinner, frame, ruta_gif="qrc/imagenes/spinner.gif"):
        """
        La clase hija debe llamar a este método pasándole sus propios componentes
        después de inicializar su interfaz (setupUi).
        """
        self.controlador_spinner = SpinnerUi(label_spinner, frame, ruta_gif, parent=self)
        
    def mostrar_spinner_modal(self):
        """Método seguro para encender el spinner desde cualquier hijo"""
        if self.controlador_spinner:
            self.controlador_spinner.mostrar()
            
    def ocultar_spinner_modal(self):
        """Método seguro para apagar el spinner desde cualquier hijo"""
        if self.controlador_spinner:
            self.controlador_spinner.ocultar()
