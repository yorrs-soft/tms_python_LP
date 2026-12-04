from PyQt5.QtCore import Qt
from Modulos.delegatemaster.delegateMaster import BaseIconDelegate

class DelegateProgramacionFletes(BaseIconDelegate):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.column_handlers = {
            9: self.handler_porgramacion_viaje,
        }


    def handler_porgramacion_viaje(self, painter, option, index):
        if index.data().strip() == 'OK':
            icono = ":/icons/asociada_svg"
        elif index.data().strip() == 'NO':
            icono = ":/icons/check_not"
        else:
            icono = ":/icons/check_negro"

        self.paint_check_icon(painter, index, option.rect, icono)
