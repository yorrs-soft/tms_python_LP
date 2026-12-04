from typing import TYPE_CHECKING

from Modulos.consumo_apis_servidor.api_tms.api_conductores import ApiConductores
from Modulos.menu_herramientas.conductores.conductor_model import ConductorModel
from Modulos.menu_herramientas.conductores.conductores_dto import ConductoresDTO
from generales.funcionesGenerales import seleccion_proceso

if TYPE_CHECKING:
    from Modulos.menu_herramientas.conductores.main_conductores import MainConductores

class ConductorController:
    def __init__(self, modelo, parent:"MainConductores"):
        self.vista = parent
        self.modelo:ConductorModel = modelo
        self.api = ApiConductores

    def iniciar_logica(self):
        self.cargar_datos_tabla()

    def cargar_datos_tabla(self):
        self.filtrar_conductores()

    def filtrar_conductores(self):
        texto = self.vista.search.text().strip()

        self.vista.ejecutar_api_con_modal(
            funcion_api=self.api.listar_conductores_filtro,
            callback_exito=self.procesar_response,
            mostrar_alerta_exito=False,
            filtro=texto
        )

    def procesar_response(self, datos):
        data_parseada = self.modelo.parsea_sql_to_modelo(datos, modelo=ConductoresDTO)
        self.modelo.set_lista_completa(data_parseada)
        self.vista.llenar_tabla()
    
    def eliminar_registro(self):
        item = self.modelo.get_objeto_seleccionado()
        if not item : return

        if not seleccion_proceso(self.vista, 'Eliminar', '¿ Desea eliminar el conductor seleccionado ?'):
            return

        self.vista.ejecutar_api_con_modal(
            funcion_api=self.api.eliminar_conductor,
            callback_exito=self.procesar_eliminacion,
            dni=item.dni_conductor
        )

    def procesar_eliminacion(self, datos):
        self.cargar_datos_tabla()
        
