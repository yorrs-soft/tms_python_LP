from Modulos.menu_herramientas.conductores.conductores_dto import ConductoresDTO
from generales.toolsutils.modelo_filtro_base import ModeloFiltroBase
from generales.toolsutils.utilitarios import Utilitarios


class ConductorModel(ModeloFiltroBase):
    def __init__(self):
        super().__init__()
        self.objeto_actual = None
        self.lista_completa = []

    def set_objeto_seleccionado(self, objeto):
        self.objeto_actual = objeto

    def get_objeto_seleccionado(self):
        return self.objeto_actual

    def set_lista_completa(self, lista):
        self.lista_completa = lista

    def get_lista_completa(self):
        return self.lista_completa
    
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
