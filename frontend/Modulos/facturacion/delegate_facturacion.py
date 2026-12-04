from Modulos.facturacion.facturas.facturas_dto import FacturaDTO
from PyQt5.QtCore import Qt
from Modulos.delegatemaster.delegateMaster import BaseIconDelegate

class DelegateFacturacion(BaseIconDelegate):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.column_handlers = {
            6: self.handler_estados_cobros,
        }

    def handler_estados_cobros(self, painter, option, index):
        index_col0 = index.model().index(index.row(), 0)
        objeto_modelo:FacturaDTO = index_col0.data(Qt.UserRole)

        icono = ":/icons/check_not"

        if objeto_modelo.estado_cobro == 'PENDIENTE':
            icono = ":/icons/check_not"

        elif objeto_modelo.estado_cobro == 'COBRADO':
            icono = ":/icons/asociada_svg"

        elif objeto_modelo.estado_cobro == 'PARCIAL':
            icono = ":/icons/check_parcial"
            
        self.paint_check_icon(painter, index, option.rect, icono)