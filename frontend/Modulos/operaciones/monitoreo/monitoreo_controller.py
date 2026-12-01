

from typing import TYPE_CHECKING

from Modulos.consumo_apis_servidor.api_tms.api_programacion import ApiProgramacion
from Modulos.operaciones.monitoreo.monitoreo_dto import MonitoreoDTO
from Modulos.operaciones.monitoreo.monitoreo_model import MonitoreoModel
from Modulos.operaciones.monitoreo.views.asociar_guias import AsociarGuiasView
from generales.funcionesGenerales import seleccion_proceso

if TYPE_CHECKING:
    from Modulos.operaciones.monitoreo.main_monitoreo_viaje import MainMonitoreoViaje
    

class MonitoreoController:
    def __init__(self, modelo, parent:"MainMonitoreoViaje") -> None:
        self.vista = parent
        self.modelo:MonitoreoModel = modelo

        self.api = ApiProgramacion
        self.lista_guias = []
        
    def iniciar_logica(self):
        self.cargar_eventos()
        self.cargar_datos_tabla()


    def cargar_eventos(self):
        pass

    def cargar_datos_tabla(self):
        self.vista.ejecutar_api_con_modal(
            funcion_api= self.api.listar_monitoreo,
            callback_exito=self.procesar_response,
            mostrar_alerta_exito=False
        )

    def procesar_response(self, datos):
        if not datos: return
     
        data_parseada =self.modelo.parsea_sql_to_modelo(datos, modelo=MonitoreoDTO)
        self.modelo.set_lista_completa(data_parseada)
        self.vista.llenar_tabla()


    # -- FUNCIONES MENU CONTEXTUAL ----------
    def eliminar_viaje(self):
        item = self.modelo.get_objeto_seleccionado()
        if not item: return

        if seleccion_proceso(self.vista, 'Eliminar viaje', '¿ Desea eliminar el registro seleccionado ?'):
            print(item.id_viaje)

            self.vista.ejecutar_api_con_modal(
                funcion_api= self.api.eliminar_viaje_programado,
                callback_exito=self.procesar_eliminacion,
                id_viaje = item.id_viaje
            )

    def procesar_eliminacion(self, data):
        print(data)



    # -- PROCESO DE GUIAS ----------
    def ver_asociar_guias(self):
        viaje = self.modelo.get_objeto_seleccionado()
        if viaje is None:
            return

        self.vista.ejecutar_api_con_modal(
            funcion_api=self.api.listar_guias_de_Viaje,
            callback_exito=self._abrir_ventana_guias,
            mostrar_alerta_exito=False,
            codigo_viaje=viaje.id_viaje,
        )

    def _abrir_ventana_guias(self, guias):
        self.ventana_guias = AsociarGuiasView(self.modelo, self.vista)
        self.ventana_guias.cargar_guias(guias)
        self.ventana_guias.show()