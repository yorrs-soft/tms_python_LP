from typing import List, Optional

from Modulos.facturacion.facturas.facturas_dto import FacturaDTO, ViajesPendientesFacturaDTO
from PyQt5.QtGui import QColor
from generales.toolsutils.modelo_filtro_base import ModeloFiltroBase
from generales.toolsutils.utilitarios import Utilitarios


class FacturasModel(ModeloFiltroBase):
    def __init__(self):
        self.objeto_actual: Optional[FacturaDTO] = None
        self.lista_completa: list[FacturaDTO] = []
        self.lista_seleccionados:list[ViajesPendientesFacturaDTO] = []
   
    def set_objeto_seleccionado(self, objeto: Optional[FacturaDTO]):
        self.objeto_actual = objeto
        self.detalle_actual = None

    def get_objeto_seleccionado(self) -> Optional[FacturaDTO]:
        return self.objeto_actual

    def set_lista_completa(self, lista: list[FacturaDTO]):
        self.lista_completa = lista
        self.set_objeto_seleccionado(None)

    def get_lista_completa(self) -> list[FacturaDTO]:
        return self.lista_completa

    def get_lista_seleccionados(self):
        return self.lista_seleccionados

    def get_limpiar_listas(self):
        self.objeto_actual = None
        self.lista_seleccionados.clear()


    def parsea_sql_to_modelo(self, data_sql, columna_orden=None, modelo=None):
        if columna_orden == None:
            lista_ordenada = data_sql
        else:
            lista_ordenada = sorted(data_sql, key = lambda x: x[columna_orden], reverse=True)
        try:
            lista_parseada = Utilitarios().parsear_rst_to_modelo(lista_ordenada, modelo)
            return lista_parseada
        except:
            return []

    def toggle_seleccionado(self, objeto:ViajesPendientesFacturaDTO):
        id_buscar = objeto.codigo_viaje

        for i, item in enumerate(self.lista_seleccionados):
            if item.codigo_viaje == id_buscar:
                self.lista_seleccionados.pop(i)
                return
        self.lista_seleccionados.append(objeto)

    def get_total_seleccionado(self):
        return sum([ x.flete for x in self.lista_seleccionados])