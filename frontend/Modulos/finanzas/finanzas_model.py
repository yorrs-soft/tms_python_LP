from typing import List, Optional

from Modulos.facturacion.facturas.facturas_dto import FacturaDTO, ViajesPendientesFacturaDTO
from Modulos.finanzas.finanzas_dto import FinanzasDTO
from PyQt5.QtGui import QColor
from generales.toolsutils.utilitarios import Utilitarios


class FinanzasModel:
    def __init__(self):
        self.objeto_actual: Optional[FinanzasDTO] = None
        self.lista_completa: list[FinanzasDTO] = []

        self._ruc:str = ''
   
    def set_objeto_seleccionado(self, objeto: Optional[FinanzasDTO]):
        self.objeto_actual = objeto
        self.detalle_actual = None

    def get_objeto_seleccionado(self) -> Optional[FinanzasDTO]:
        return self.objeto_actual

    def set_lista_completa(self, lista: list[FinanzasDTO]):
        self.lista_completa = lista
        self.set_objeto_seleccionado(None)

    def get_lista_completa(self) -> list[FinanzasDTO]:
        return self.lista_completa

    def get_ruc(self):
        return self._ruc

    def set_ruc(self, valor):
        self._ruc = valor
        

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
