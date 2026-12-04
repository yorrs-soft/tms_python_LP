
from typing import List, Optional

from Modulos.menu_herramientas.clientes_proveedores.clientes_dto import ClientesDTO
from generales.toolsutils.modelo_filtro_base import ModeloFiltroBase
from generales.toolsutils.utilitarios import Utilitarios

class UnidadesModel(ModeloFiltroBase):
    def __init__(self):
        super().__init__()
        self.objeto_actual: Optional[ClientesDTO] = None
        self.lista_completa: List[ClientesDTO] = []
        self.array_placas = []
        self.lista_seleccionados: List[ClientesDTO] = []

   
    def set_objeto_seleccionado(self, objeto):
        self.objeto_actual = objeto

    def get_objeto_seleccionado(self) -> Optional[ClientesDTO]:
        return self.objeto_actual
    
    def set_lista_completa(self, lista: List[ClientesDTO]):
        self.lista_completa = lista

    def get_lista_completa(self):
        return self.lista_completa
 
    
    # ¡La lógica de negocio vive en el modelo! ................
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