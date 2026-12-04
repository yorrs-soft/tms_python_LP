

from typing import TYPE_CHECKING

from Modulos.consumo_apis_servidor.api_tms.api_clientes import ApiClientes
from Modulos.menu_herramientas.clientes_proveedores.cliente_model import ClienteModel
from Modulos.menu_herramientas.clientes_proveedores.clientes_dto import ClientesDTO
from generales.funcionesGenerales import seleccion_proceso


if TYPE_CHECKING:
    from Modulos.menu_herramientas.clientes_proveedores.main_clientes import MainClientes
    

class ClienteController:
    def __init__(self, modelo, parent:"MainClientes") -> None:
        self.vista = parent
        self.modelo:ClienteModel = modelo

        self.api = ApiClientes
     
    def iniciar_logica(self):
        self.cargar_eventos()
        self.cargar_datos_tabla()

    def cargar_eventos(self):
        pass
        

    # -- MOSTRAR INFORMACION ---    
    def cargar_datos_tabla(self):
        self.vista.ejecutar_api_con_modal(
            funcion_api= self.api.listar_clientes,
            callback_exito=self.procesar_response,
            mostrar_alerta_exito=False
        )

    # -- Filtro .
    def filtrar_clientes(self):       
        texto_buscar= self.vista.search.text().strip()

        self.vista.ejecutar_api_con_modal(
            funcion_api= self.api.listar_clientes_filtro,
            callback_exito=self.procesar_response,
            mostrar_alerta_exito=False,
            filtro=texto_buscar
        )

    def procesar_response(self, datos):
        data_parseada =self.modelo.parsea_sql_to_modelo(datos, modelo=ClientesDTO)
        self.modelo.set_lista_completa(data_parseada)
        self.vista.llenar_tabla()


    # -- FUNCIONES MENU CONTEXTUAL ---------
    # --------------------------------------
    def eliminar_registro(self):
        if seleccion_proceso(self.vista, 'Eliminar', ' ¿ Desea eliminar el cliente seleccionado ?'):
            item = self.modelo.get_objeto_seleccionado()
            if not item : return

            valor_ruc = item.ruc

            self.vista.ejecutar_api_con_modal(
                funcion_api= self.api.eliminar_cliente,
                callback_exito=self.procesar_eliminacion,
                mostrar_alerta_exito=False,
                ruc=valor_ruc
            )

    def procesar_eliminacion(self, data):
        self.vista.get_tabla().removeRow(self.vista.getFila())




