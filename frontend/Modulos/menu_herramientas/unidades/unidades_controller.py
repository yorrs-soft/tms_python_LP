

from typing import TYPE_CHECKING

from Modulos.consumo_apis_servidor.api_tms.api_unidades import ApiUnidades
from Modulos.menu_herramientas.clientes_proveedores.cliente_model import ClienteModel
from Modulos.menu_herramientas.unidades.registro_view import RegistroUnidadesView
from Modulos.menu_herramientas.unidades.unidades_dto import UnidadesDTO
from generales.funcionesGenerales import seleccion_proceso

if TYPE_CHECKING:
    from Modulos.menu_herramientas.unidades.main_unidades_view import MainUnidadesView
    

class UnidadesController:
    def __init__(self, modelo, parent:"MainUnidadesView") -> None:
        self.vista = parent
        self.modelo:ClienteModel = modelo

        self.api = ApiUnidades
     
    def iniciar_logica(self):
        self.cargar_datos_tabla()
        self.eventos()


    def eventos(self):
        self.vista.bt_nuevo.clicked.connect(self.abrir_ventana_nueva)

    def cargar_datos_tabla(self):
        self.vista.ejecutar_api_con_modal(
            funcion_api= self.api.listar_unidades,
            callback_exito=self.procesar_respuesta,
            mostrar_alerta_exito=False
        )

    # -- Filtro .
    def filtrar_unidades(self):       
        texto_buscar= self.vista.search.text().strip()

        self.vista.ejecutar_api_con_modal(
            funcion_api= self.api.listar_clientes_filtro,
            callback_exito=self.procesar_response,
            mostrar_alerta_exito=False,
            filtro=texto_buscar
        )

    def procesar_respuesta(self, datos):
        data_parseada =self.modelo.parsea_sql_to_modelo(datos, modelo=UnidadesDTO)
        self.modelo.set_lista_completa(data_parseada)
        self.vista.llenar_tabla()


    # -- FUNCIONES MENU CONTEXTUAL ---------
    # --------------------------------------
    # def eliminar_registro(self):
    #     if seleccion_proceso(self.vista, 'Eliminar', ' ¿ Desea eliminar el cliente seleccionado ?'):
    #         item = self.modelo.get_objeto_seleccionado()
    #         if not item : return

    #         valor_ruc = item.ruc

    #         self.vista.ejecutar_api_con_modal(
    #             funcion_api= self.api.eliminar_cliente,
    #             callback_exito=self.procesar_eliminacion,
    #             mostrar_alerta_exito=False,
    #             ruc=valor_ruc
    #         )

    # def procesar_eliminacion(self, data):
    #     self.vista.get_tabla().removeRow(self.vista.getFila())



    # -- VENTANAS VARIAS -----

    def abrir_ventana_nueva(self):
        self.ventana_nueva = RegistroUnidadesView(self.vista)
        self.ventana_nueva.signal_guardado.connect(self.guardar_registro_recibido)
        self.ventana_nueva.show()

    def guardar_registro_recibido(self, data):
        datos_json = {
            **data,
            "usuario": 43665349
        }

        self.vista.ejecutar_api_con_modal(
            funcion_api= self.api.crear_unidad,
            callback_exito=self.procesar_guardado,
            datos_json =datos_json
        )

    def procesar_guardado(self, data):
        self.vista.proceso_limpiar_filtro()
        self.ventana_nueva.close()




