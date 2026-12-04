from typing import List, Optional

from Modulos.finanzas.finanzas_dto import FacturasPendientesDTO, FinanzasDTO
from PyQt5.QtGui import QColor
from generales.toolsutils.modelo_filtro_base import ModeloFiltroBase
from generales.toolsutils.utilitarios import Utilitarios


class FinanzasModel(ModeloFiltroBase):
    def __init__(self):
        self.objeto_actual: Optional[FinanzasDTO] = None
        self.lista_completa: list[FinanzasDTO] = []
        self.lista_completa_pendientes: list[FacturasPendientesDTO] = []
        
        self.objeto_actual_pendientes: Optional[FacturasPendientesDTO] = None
        self.lista_seleccionados: List[FacturasPendientesDTO] = []

        self._ruc:str = ''
   
    def set_objeto_seleccionado(self, objeto: Optional[FinanzasDTO]):
        self.objeto_actual = objeto
    
    def get_objeto_seleccionado(self) -> Optional[FinanzasDTO]:
        return self.objeto_actual

    def set_lista_completa(self, lista: list[FinanzasDTO]):
        self.lista_completa = lista
        self.set_objeto_seleccionado(None)

    def get_lista_completa(self) -> list[FinanzasDTO]:
        return self.lista_completa

    def set_lista_completa_pendientes(self, objeto: List[FacturasPendientesDTO]):
        self.lista_completa_pendientes = objeto

    def get_lista_completa_pendientes(self) -> List[FacturasPendientesDTO]:
        return self.lista_completa_pendientes

    def set_lista_seleccionados(self, data:List[FacturasPendientesDTO]):
        self.lista_seleccionados = data

    def limpiar_listas(self):
        self.lista_seleccionados.clear()
        self.lista_completa_pendientes.clear()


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

    def toggle_seleccionado(self, objeto:FacturasPendientesDTO):
        id_buscar = objeto.id_factura

        for i, item in enumerate(self.lista_seleccionados):
            if item.id_factura == id_buscar:
                self.lista_seleccionados.pop(i)
                return
        self.lista_seleccionados.append(objeto)