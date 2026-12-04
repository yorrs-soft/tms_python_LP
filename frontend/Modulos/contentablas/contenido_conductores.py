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

    def tabla_conductores(self, ntabla, rst, referencia: int):
        fila = referencia
        for x in rst:
            ntabla.insertRow(fila)
            ntabla.setItem(fila, 0, setitemTabla(self, 'colum', x.dni_conductor, 'C', colorB=self.colores.color_floral, data_obj=x))
            ntabla.setItem(fila, 1, setitemTabla(self, 'colum', x.tipo_documento, 'C'))
            ntabla.setItem(fila, 2, setitemTabla(self, 'colum', f" {x.nombres} {x.apellidos}", 'I'))
            ntabla.setItem(fila, 3, setitemTabla(self, 'colum', x.licencia, 'C'))
            ntabla.setItem(fila, 4, setitemTabla(self, 'colum', x.categoria_licencia, 'C'))
            ntabla.setItem(fila, 5, setitemTabla(self, 'colum', x.vcto_licencia, 'C'))
            vencida = x.licencia_vencida()
            estado = "VENCIDA" if vencida else "VIGENTE"
            color = self.colores.color_rojo_monto if vencida else self.colores.color_letra
            ntabla.setItem(fila, 6, setitemTabla(self, 'colum', estado, 'C', colorF=color))
            ntabla.setItem(fila, 7, setitemTabla(self, 'colum', x.estado_disponibilidad, 'C'))
            fila += 1
        ntabla.resizeRowsToContents()
