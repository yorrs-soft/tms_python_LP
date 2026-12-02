from typing import TYPE_CHECKING

from Modulos.consumo_apis_servidor.api_tms.api_finanzas import ApiFinanzas
from Modulos.finanzas.controller.movimiento_controller import MovimientosController
from Modulos.finanzas.finanzas_dto import FinanzasDTO
from Modulos.finanzas.finanzas_model import FinanzasModel
from Modulos.finanzas.views.registro_movimientos import RegistroMovimientosView

if TYPE_CHECKING:
    from Modulos.finanzas.views.finanzas_view import FinanzasView

class FinanzasController():
    def __init__(self, modelo: FinanzasModel, parent:'FinanzasView'):
        
        self.vista = parent
        self.api_finanzas = ApiFinanzas
        self.modelo = modelo
        self.controler_movimientos = MovimientosController(self.modelo, self.vista)

    def iniciar_logica(self):
        self.cargar_datos_tabla()
        self.eventos()


    def eventos(self):
        self.vista.bt_registrar.clicked.connect(self.abrir_registro_movimientos)
        self.cargar_datos_tabla()

    def cargar_datos_tabla(self):
        self.vista.ejecutar_api_con_modal(
            funcion_api=self.api_finanzas.listar_finanzas,
            callback_exito=self.procesar_listado,
            mostrar_alerta_exito=False,
        )

    def procesar_listado(self, datos):
        if not datos: return
        
        data_parseada =self.modelo.parsea_sql_to_modelo(datos, modelo=FinanzasDTO)
        self.modelo.set_lista_completa(data_parseada)
        self.vista.llenar_tabla()


    #   # -- REGISTRO FACTURA ----
    # def abrir_nuevo_registro(self):
    #     self.ventana_nueva = RegistroFacturaView(self.modelo, self.vista)
    #     self.ventana_nueva.signal_procesa_factura.connect(self.procesar_registro_factura)
    #     self.ventana_nueva.show()


    # # -- PROCESAMOS REGISTRO DE FACTURA --------
    # def procesar_registro_factura(self, data_formulario):
    #     self.data_formulario = data_formulario

    #     self.vista.ejecutar_api_con_modal(
    #         funcion_api=self.api_factura.registrar_factura,
    #         callback_exito=self.procesar_guardado_factura,
    #         data_json= data_formulario
    #     )

    # def procesar_guardado_factura(self, data):
    #     print(data)
    #     self.ventana_nueva.close()


    # -- VENTANAS VARIAS ----
    def abrir_registro_movimientos(self):
        self.controler_movimientos.iniciar_ventana_movimiento()
        # self.ventana_movimientos = RegistroMovimientosView(self.modelo, self.vista)
        # self.ventana_movimientos.show()

