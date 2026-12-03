from PyQt5.QtCore import Qt
from Modulos.delegatemaster.delegateMaster import BaseIconDelegate

class DelegateMonitoreo(BaseIconDelegate):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.column_handlers = {
            8: self.handler_guia_recibida,
            9: self.handler_ok_not,
        }


    def handler_guia_recibida(self, painter, option, index):
        icono = ":/icons/check_not"
        if index.data().strip() == 'OK':
            icono = ":/icons/asociada_svg"
        elif index.data().strip() == 'NO':
            icono = ":/icons/check_not"
        # else:
        #     icono = ":/icons/check_negro"

        self.paint_check_icon(painter, index, option.rect, icono)
