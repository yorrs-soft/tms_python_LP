from PyQt5 import QtWidgets, uic
from PyQt5.QtCore import Qt, QObject, QEvent, QDate, QLocale

from PyQt5.QtGui import QIcon, QColor, QPainter
from PyQt5.QtWidgets import ( QCheckBox, QDialog, QComboBox, QMessageBox, QLineEdit, QDateEdit, QStyledItemDelegate)

# from generales.funcionesFormato import colores
from generales.colores_app import ColoresApp
from generales.funcionesGenerales import fecha_actual, validatorNumero


class BaseIconDelegate(QStyledItemDelegate):
    def __init__(self, parent=None):
        super().__init__(parent)
        # Las clases hijas llenarán este diccionario
        self.column_handlers = {}
        self.colores = ColoresApp()

    def paint(self, painter, option, index):
       # 1. Pintar el fondo (común para todos)
        self.set_cell_colors(painter, option)

        # 2. Buscar si hay un manejador para esta columna
        handler = self.column_handlers.get(index.column())

        if handler:
            handler(painter, option, index)
        else:
            super().paint(painter, option, index)

    # --- Métodos de Ayuda Comunes ---

    def set_cell_colors(self, painter, option):
        painter.fillRect(option.rect, QColor(self.colores.color_default))

    def paint_check_icon(self, painter, index, rect, icon_path):
        painter.save()
        icon = QIcon(icon_path)
        pixmap = icon.pixmap(16, 16)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        painter.drawPixmap(rect.center() - pixmap.rect().center(), pixmap)
        painter.restore()
        
    def paint_content(self, painter, rect, text):
        painter.setPen(QColor('#2C3E50'))    
        painter.drawText(rect, Qt.AlignCenter, text)


    def handler_av_check(self, painter, option, index):
        """Pinta ícono 'asociada_svg' si es 'AV', si no 'check_blanco'."""
        if index.data().strip() == 'AV':
            icono = ":/icons/asociada_svg"
        else:
            icono = ":/icons/check_blanco"
        self.paint_check_icon(painter, index, option.rect, icono)

    def handler_ok_or_dash(self, painter, option, index):
        """Pinta ícono 'asociada_svg' si es 'OK', si no un guión '-'."""
        if index.data().strip() == 'OK':
            icono = ":/icons/asociada_svg"
            self.paint_check_icon(painter, index, option.rect, icono)
        else:
            self.paint_content(painter, option.rect, '-')

    def handler_ok_not(self, painter, option, index):
        if index.data().strip() == 'OK':
            icono = ":/icons/asociada_svg"
        else:
            icono = ":/icons/check_not"

        self.paint_check_icon(painter, index, option.rect, icono)

    def handler_ok_guion(self, painter, option, index):
        if index.data().strip() == '-' or index.data().strip() == '--':
            self.paint_content(painter, option.rect, '-')
        else:
            icono = ":/icons/asociada_svg"
            self.paint_check_icon(painter, index, option.rect, icono)

    def handler_ok_not_cobro(self, painter, option, index):
        if index.data().strip() == 'FN':
            icono = ":/icons/asociada_svg"
        else:
            icono = ":/icons/check_not"

        self.paint_check_icon(painter, index, option.rect, icono)

    def handler_ok_not_especial(self, painter, option, index):
        texto_celda = index.data().strip()
        index_col0 = index.model().index(index.row(), 0)
        objeto_modelo = index_col0.data(Qt.UserRole)

        if objeto_modelo.tipo_salida == 'N':
            self.paint_content(painter, option.rect, '-')
        
        elif objeto_modelo.tipo_salida == 'TS':
            icono = ":/icons/check_pdf"
            self.paint_check_icon(painter, index, option.rect, icono)

        elif texto_celda != 'OK' and objeto_modelo.tipo_salida == 'P':
            icono = ":/icons/check_not"
            # painter.fillRect(option.rect, QColor("#E74C3C")) # Un rojo elegante (Alizarin)
            self.paint_check_icon(painter, index, option.rect, icono)
        else:
            icono = ":/icons/asociada_svg"
        
            self.paint_check_icon(painter, index, option.rect, icono)

    def handler_ok_not_especial_detalle(self, painter, option, index):
        texto_celda = index.data().strip()
        index_col0 = index.model().index(index.row(), 0)
        objeto_modelo = index_col0.data(Qt.UserRole)

        if objeto_modelo.tipo_registro in ['N', 'TS']:
            self.paint_content(painter, option.rect, '')

        elif texto_celda != 'OK' and objeto_modelo.tipo_registro == 'P':
            # self.paint_content(painter, option.rect, 'X')
            icono = ":/icons/check_pendiente"
            self.paint_check_icon(painter, index, option.rect, icono)
            
        elif texto_celda == 'OK' and objeto_modelo.tipo_registro == 'P':
            icono = ":/icons/check_svg"
            self.paint_check_icon(painter, index, option.rect, icono)

    def handler_unidades_km(self, painter, option, index):
        texto_celda = index.data().strip()
        index_col0 = index.model().index(index.row(), 0)
        objeto_modelo = index_col0.data(Qt.UserRole)

        # if objeto_modelo.km_restante < -400:
        if objeto_modelo.status_mtto == "CRITICO":
            icono = ":/icons/check_not"
            self.paint_check_icon(painter, index, option.rect, icono)

        # elif -400<= objeto_modelo.km_restante <= 400:
        elif objeto_modelo.status_mtto == "INMEDIATO" :
            icono = ":/icons/inmediato"
            self.paint_check_icon(painter, index, option.rect, icono)

        # elif objeto_modelo.km_restante > 0:
        elif objeto_modelo.status_mtto == "OPERATIVO":
            icono = ":/icons/asociada_svg"
            self.paint_check_icon(painter, index, option.rect, icono)
        # else:
        #    self.paint_content(painter, option.rect, '-')


    def handler_pdf_check(self, painter, option, index):
        """Pinta ícono 'check_pdf' si es 'OK', o un guión '-' si es 'NO'."""
        if index.data().strip() == 'OK':
            icono = ":/icons/check_pdf"
            self.paint_check_icon(painter, index, option.rect, icono)
        elif index.data().strip() == 'NO':
            self.paint_content(painter, option.rect, '-')


# ================================================
# -- Delegato para edicion de celdas .............
class BaseEditorDelegate(QStyledItemDelegate): 
    EDITOR_STYLE = '''
        QLineEdit, QDateEdit {
            border:1px solid rgba(0,0,0,0.35);
            border:none;
            background: #fff5cb;
        }

           /* --- NUEVO: Estilos para el calendario (Cabecera Azul) --- */
        QCalendarWidget QWidget#qt_calendar_navigationbar {
            background-color: #0078D7; /* Azul fuerte para la cabecera */
        }
        QCalendarWidget QToolButton {
            color: white; /* Texto blanco para el mes y año */
            border-radius: 2px;
            background-color: #0078D7;
            padding:4px;
        }
        QCalendarWidget QToolButton:hover {
            background-color: #006FC7; 
        }

        QCalendarWidget QAbstractItemView:enabled {
            background-color: #ffffff; /* Fondo blanco para los días */
            selection-background-color: #0078D7; /* Azul para el día seleccionado */
            selection-color: white;
        }

        QCalendarWidget QMenu:hover {
            background-color: black;
        }
        
        QCalendarWidget QSpinBox {
            background-color: white; /* Fondo de la caja de años */
            color: black;
        }

    '''

    def __init__(self, parent):
        super().__init__(parent)

        self.parent_main = parent
        self.editor_creators = {}
        self.editor_setters = {}
        self.model_setters = {}
        self.locale = QLocale(QLocale.Spanish, QLocale.Peru)
        self.valor_original = 0
        self.valor_texto = ""

    def createEditor(self, parent, option, index):
        creator_func = self.editor_creators.get(index.column())
        if creator_func:
            return creator_func(parent)
        
        # Si no, no se crea ningún editor
        return super().createEditor(parent, option, index)  


    # -- Editor delegate ...........................
    # ..............................................
    def setEditorData(self, editor, index,):
        setter_func = self.editor_setters.get(index.column())
        if setter_func:
            setter_func(editor, index)
        else:
            self._default_set_editor_data(editor, index)


    def _default_set_editor_data(self, editor, index):
        value = index.model().data(index, Qt.EditRole)
        
        self.valor_texto = str(value if value is not None else "").strip()
    
        if isinstance(editor, QLineEdit):
            # value_clean = str(value if value is not None else "").strip()
            editor.setText(self.valor_texto)
            editor.setCursorPosition(len(editor.text()))
        else:
            super().setEditorData(editor, index) 

    # -- Setter para Numeros ....
    def _set_numeric_data(self, editor, index, decimals=2):
        if not isinstance(editor, QLineEdit): return
        value = index.model().data(index, Qt.EditRole)
        self.valor_original = value

        try:
            num_val = float(str(value).replace(',','').strip())
            editor.setText(str(num_val))
            editor.setCursorPosition(len(editor.text()))
        except (ValueError, TypeError):
            editor.setText('0')
        
    # -- Setter para fechas ......
    def _set_date_data(self, editor, index):
        if not isinstance(editor, QDateEdit): return        
        value = index.model().data(index, Qt.EditRole)
        try:
            date_obj = QDate.fromString(str(value), "dd-MM-yyyy")
            editor.setDate(date_obj)
        except:
            editor.setDate(QDate.currentDate())


    # -- Model delegate .............................
    # Sucede despues que se da enter ----------------
    def setModelData(self, editor, model, index):
        model_setter_func = self.model_setters.get(index.column())  
        if model_setter_func:
            model_setter_func(editor, model, index)
        else:
            self._default_set_model_data(editor, model, index)

    def _default_set_model_data(self, editor, model, index):
        if isinstance(editor, QLineEdit):
            model.setData(index, editor.text(), Qt.EditRole)
        else:
            super().setModelData(editor, model, index)

    def _set_numeric_model_data(self, editor, model, index, formatoNume = '0,.2f'):
        if not isinstance(editor, QLineEdit): return      
        text = editor.text()

        try:
            num_val = float(text) 
            model.setData(index, format(num_val, formatoNume), Qt.EditRole)
            return True
        except ValueError:
            QMessageBox.warning(self.parent_main, 'Advertencia', 'Formato de número Incorrecto')
            model.setData(index, self.valor_original, Qt.EditRole)
            return False

    def _set_numeric_model_data_sin_updatetexto(self, editor, model, index, formatoNume = '0,.2f'):
        if not isinstance(editor, QLineEdit): return      
        text = editor.text()

        try:
            num_val = float(text) 
            model.setData(index, format(num_val, formatoNume), Qt.EditRole)
            return True
        except ValueError:
            QMessageBox.warning(self.parent_main, 'Advertencia', 'Formato de número Incorrecto')
            return False

    def _set_date_model_data(self, editor, model, index):
        if not isinstance(editor, QDateEdit): return
        date_str = editor.date().toString("dd-MM-yyyy")
        model.setData(index, date_str, Qt.EditRole)
    

    # -- Funciones de ayuda para la CREACION DE WIDGETS -------------------
    # ---------------------------------------------------------------------
    def create_date_editor(self, parent):
        editor = QDateEdit(parent)
        editor.setStyleSheet(self.EDITOR_STYLE)
        editor.setCalendarPopup(True)  # Muestra el calendario al hacer clic
        editor.setDisplayFormat("dd-MM-yyyy")
        fecha_actual(self, editor)

        return editor

    def create_numeric_editor(self, parent):
        editor = self._create_styled_line_edit(parent)
        self._validar_numero(editor)  
        editor.setAlignment(Qt.AlignRight | Qt.AlignVCenter) 
        return editor

    def create_check(self, parent):
        editor = self._create_styled_check_edit(parent)
        return editor

    def _create_styled_line_edit(self, parent):
        line = QLineEdit(parent)
        line.setStyleSheet(self.EDITOR_STYLE)
        return line

    def _create_styled_check_edit(self, parent):
        line = QCheckBox(parent)
        return line

    def _create_styled_combo_edit(self, parent):
        line = QComboBox(parent)
        line.setStyleSheet(self.EDITOR_STYLE)
        return line

    def _validar_numero(self, editor, regex_str=None):
        validatorNumero(self, editor, "[1234567890.]+")

