from Modulos.menu_herramientas.conductores.conductores_dto import ConductoresDTO
from PyQt5.QtCore import Qt

from generales.colores_app import ColoresApp
from generales.funcionesGenerales import setitemTabla, setitemTabla_color


class contenidoConductores():
    def __init__(self):
        self.colores = ColoresApp()
        self.colorLetra = self.colores.color_letra

    def tabla_lista_conductores(self, ntabla, rst, referencia: int):
        fila = referencia
        for x in rst:
            ntabla.insertRow(fila)
            ntabla.setItem(fila, 0, setitemTabla_color(self, 'colum', " " + str(x[0]), 'I', '#ffffdc', self.colorLetra))
            ntabla.setItem(fila, 1, setitemTabla(self, 'colum', " " + str(x[1]), 'I'))
            ntabla.item(fila, 0).setFlags(Qt.ItemIsEnabled)
            fila += 1

    def tabla_conductores(self, tabla, rst, referencia: int):
        fila = referencia
        for x in rst:
            x:ConductoresDTO=x

            tabla.insertRow(fila)
            tabla.setItem(fila, 0, setitemTabla(self, 'colum', x.dni_conductor, 'C', colorB=self.colores.color_floral, data_obj=x))
            tabla.setItem(fila, 1, setitemTabla(self, 'colum', x.tipo_documento, 'C'))
            tabla.setItem(fila, 2, setitemTabla(self, 'colum', f" {x.nombres} {x.apellidos}", 'I'))
            tabla.setItem(fila, 3, setitemTabla(self, 'colum', x.licencia, 'C'))
            tabla.setItem(fila, 4, setitemTabla(self, 'colum', x.categoria_licencia, 'C'))
            tabla.setItem(fila, 5, setitemTabla(self, 'colum', x.vcto_licencia_formateada, 'C'))
            
            vencida = x.licencia_vencida
            estado = "VENCIDA" if vencida else "VIGENTE"
            color = self.colores.color_rojo_monto if vencida else self.colores.color_letra
            tabla.setItem(fila, 6, setitemTabla(self, 'colum', estado, 'C', colorF=color))
            tabla.setItem(fila, 7, setitemTabla(self, 'colum', x.estado_disponibilidad, 'C'))

            tabla.item(fila, 0).setFlags(Qt.ItemIsEnabled)
            tabla.item(fila, 6).setFlags(Qt.ItemIsEnabled)
            tabla.item(fila, 7).setFlags(Qt.ItemIsEnabled)

            fila += 1
        tabla.resizeRowsToContents()
