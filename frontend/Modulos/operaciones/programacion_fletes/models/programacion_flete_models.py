
from typing import List, Optional


from Modulos.operaciones.programacion_fletes.dto.programacion_fletes_dto import ProgramacionFletesDTO
from generales.toolsutils.modelo_filtro_base import ModeloFiltroBase
from generales.toolsutils.utilitarios import Utilitarios

class ProgramacionFleteModel(ModeloFiltroBase):
    def __init__(self):
        super().__init__()
        self.objeto_actual: Optional[ProgramacionFletesDTO] = None
        self.lista_completa: List[ProgramacionFletesDTO] = []

        self._lista_tractos: list = []
        self._lista_acoplados: list = []
      
    def set_objeto_seleccionado(self, objeto):
        self.objeto_actual = objeto

    def get_objeto_seleccionado(self) -> Optional[ProgramacionFletesDTO]:
        return self.objeto_actual
    
    def set_lista_completa(self, lista: List[ProgramacionFletesDTO]):
        self.lista_completa = lista

    def get_lista_completa(self):
        return self.lista_completa


    def set_lista_tractos(self, data):
        self._lista_tractos = data

    def get_lista_tractos(self):
        return self._lista_tractos

    def set_lista_acoplados(self, data):
        self._lista_acoplados = data

    def get_lista_acoplado(self):
        return self._lista_acoplados
   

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
