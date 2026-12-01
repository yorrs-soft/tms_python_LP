from typing import Optional

from Modulos.facturacion.facturas.facturas_dto import FacturaDetalleDTO, FacturaDTO
from generales.toolsutils.utilitarios import Utilitarios


class FacturasModel:
    def __init__(self):
        self.objeto_actual: Optional[FacturaDTO] = None
        self.lista_completa: list[FacturaDTO] = []
        self.detalle_actual: Optional[FacturaDetalleDTO] = None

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

    def set_detalle(self, detalle: FacturaDetalleDTO):
        self.detalle_actual = detalle

    def get_detalle(self) -> Optional[FacturaDetalleDTO]:
        return self.detalle_actual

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
