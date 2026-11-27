from PyQt5.QtCore import Qt
from PyQt5.QtGui import (QFont, QIcon)
from PyQt5.QtWidgets import QToolButton, QWidget, QGridLayout

class WidgetBuilder:
    def __init__(self, ntabla, columna):
        self.ntabla = ntabla
        self.columna = columna
        self.funcion_click = None
        self.tamanio = [40, 20]
        self.icono = 'exportapdf'
        self.texto = ''
        self.tipo_bt = Qt.ToolButtonIconOnly
        self.enabled = True  
        self.botones = [] 

        self.dic_tipos = {
            '01': Qt.ToolButtonIconOnly,
            '02': Qt.ToolButtonTextBesideIcon
        }
        
    def set_tamanio(self, width, height):
        self.tamanio = [width, height]
        return self

    def set_icono(self, icono):
        self.icono = icono
        return self

    def set_texto(self, texto):
        self.texto = texto
        return self

    def set_tipo_boton(self, tipo_bt:str):
        valor_tipo = self.dic_tipos.get(tipo_bt, '01')
        self.tipo_bt = valor_tipo
        return self

    def set_funcion_click(self, funcion):
        self.funcion_click = funcion
        return self

    def set_enabled(self, boleano):
        self.enabled = boleano
        return self

    def enable_all(self, boleano: bool):
        for btn in self.botones:
            btn.setEnabled(boleano)

    def enable_by_index(self, index: int, estado: bool):
        if 0 <= index < len(self.botones):
            self.botones[index].setEnabled(estado)


    def build(self):
        self.botones.clear()
        
        for x in range(self.ntabla.rowCount()):
            label = QToolButton(self.ntabla)
            label.setToolButtonStyle(self.tipo_bt)
            label.setAutoRaise(True)
            label.setText(self.texto)
            label.setFixedSize(*self.tamanio)
            label.setIcon(QIcon(f':/icons/{self.icono}'))
            label.setEnabled(self.enabled)

            if self.funcion_click:
                label.clicked.connect(lambda checked, btn=label: self.funcion_click(btn))

            layout = QGridLayout()
            layout.addWidget(label, 0, 0)
            layout.setContentsMargins(0, 0, 0, 0)  # Espaciado
            widget = QWidget()
            widget.setLayout(layout)
            self.ntabla.setCellWidget(x, self.columna, widget)

            self.botones.append(label)

    def crear_boton_ver_documento(tabla, columna):
        WidgetBuilder(tabla, columna) \
            .set_icono('verpdf') \
            .set_funcion_click(self.ver_documento_asociado) \
            .build()
