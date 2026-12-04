from Modulos.consumo_apis_servidor.api_tms.api_conductores import ApiConductores
from generales.funcionesGenerales import seleccion_proceso


class ConductorController:
    def __init__(self, modelo, parent):
        self.vista = parent
        self.modelo = modelo
        self.api = ApiConductores

    def iniciar_logica(self):
        self.cargar_datos_tabla()

    def cargar_datos_tabla(self):
        self.filtrar_conductores()

    def filtrar_conductores(self):
        if self.vista.ocupado:
            return
        texto = self.vista.search.text().strip()
        self.vista.set_ocupado(True)
        self.vista.ejecutar_api_con_modal(
            funcion_api=self.api.listar_conductores_filtro,
            callback_exito=self.procesar_response,
            callback_error=self.procesar_error,
            mostrar_alerta_exito=False,
            filtro=texto
        )

    def procesar_response(self, datos):
        self.modelo.set_lista_completa(self.modelo.parsea_sql_to_modelo(datos))
        self.modelo.set_objeto_seleccionado(None)
        self.vista.llenar_tabla()
        self.vista.set_ocupado(False)

    def procesar_error(self, mensaje):
        self.vista.set_ocupado(False)

    def eliminar_registro(self):
        item = self.modelo.get_objeto_seleccionado()
        if not item or self.vista.ocupado:
            return
        if not seleccion_proceso(self.vista, 'Eliminar', '¿ Desea eliminar el conductor seleccionado ?'):
            return

        self.vista.set_ocupado(True)
        self.vista.ejecutar_api_con_modal(
            funcion_api=self.api.eliminar_conductor,
            callback_exito=self.procesar_eliminacion,
            callback_error=self.procesar_error,
            dni=item.dni_conductor
        )

    def procesar_eliminacion(self, datos):
        self.vista.set_ocupado(False)
        self.cargar_datos_tabla()
