from decimal import Decimal, InvalidOperation

from Modulos.delegatemaster.delegateMaster import BaseEditorDelegate, BaseIconDelegate
from Modulos.finanzas.finanzas_dto import FinanzasDTO
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QMessageBox
from generales.funcionesGenerales import validatorNumero


class DelegateFinanzasEstilos(BaseIconDelegate):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.column_handlers = {
            # 6: self.handler_guia_recibida,
            7: self.handler_estados_cobros,
        }

    def handler_estados_cobros(self, painter, option, index):
        texto_celda = index.data().strip()
        index_col0 = index.model().index(index.row(), 0)
        objeto_modelo:FinanzasDTO = index_col0.data(Qt.UserRole)

        icono = ":/icons/check_not"

        if objeto_modelo.estado_cobro == 'PENDIENTE':
            icono = ":/icons/check_not"

        elif objeto_modelo.estado_cobro == 'COBRADO':
            icono = ":/icons/check_asociada"

        elif objeto_modelo.estado_cobro == 'PARCIAL':
            icono = ":/icons/check_parcial"
            
        self.paint_check_icon(painter, index, option.rect, icono)

class DelegateFinanzas(BaseEditorDelegate):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.parent_main = parent

        self.editor_creators = {
            1: self.create_aplica_detraccion,
        }
        self.editor_setters = {
            2: self._set_monto_factura,   
        }
        self.model_setters = {
            2: self._set_numeric_con_validacion 
        }

    # -- Creater elemento .....
    def create_aplica_detraccion(self, parent):
        editor = self._create_styled_line_edit(parent)
        validatorNumero(editor, "[SN]")
        editor.setAlignment(Qt.AlignVCenter | Qt.AlignHCenter)
        return editor

    def _set_monto_factura(self, editor, index):
        self._set_numeric_data(editor, index)
    
    def _set_numeric_con_validacion(self, editor, model, index):
        text = editor.text().strip()
        try:
           valor_ingresado = Decimal(text)
        except (InvalidOperation, ValueError):
           # texto vacío / no numérico → delega al comportamiento por defecto
           return self._set_numeric_model_data(editor, model, index)
        
        editor.blockSignals(True)
        
        # Obtenemos el objecto ---
        index_col0 = index.sibling(index.row(), 0)
        dto = index_col0.data(Qt.UserRole)
        
        if dto is not None and valor_ingresado > dto.total_factura:
           QMessageBox.warning(
               self.parent_main,
               "Monto excedido",
               f"El monto ingresado ({valor_ingresado}) no puede ser mayor "
               f"al total de la factura ({dto.total_factura})."
           )
           return 

        self._set_numeric_model_data(editor, model, index)