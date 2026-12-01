from PyQt5.QtCore import Qt
from Modulos.delegatemaster.delegateMaster import BaseIconDelegate

class DelegateFacturacion(BaseIconDelegate):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.column_handlers = {
            # 6: self.handler_guia_recibida,
            6: self.handler_ok_not,
        }