from PyQt5.QtCore import Qt
from Modulos.delegatemaster.delegateMaster import BaseIconDelegate

class DelegateUnidades(BaseIconDelegate):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.column_handlers = {
            6: self.handler_vencimiento,
            8: self.handler_vencimiento,
        }


    def handler_vencimiento(self, painter, option, index):
        if index.data().strip() == 'VIGENTE':
            icono = ":/icons/asociada_svg"
        elif index.data().strip() == 'VENCIDA':
            icono = ":/icons/check_not"
        else:
            icono = ":/icons/check_pendiente"

        self.paint_check_icon(painter, index, option.rect, icono)
