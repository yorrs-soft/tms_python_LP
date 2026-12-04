from datetime import date, datetime
from typing import TYPE_CHECKING

from Modulos.consumo_apis_servidor.api_tms.api_finanzas import ApiFinanzas
from Modulos.finanzas.controller.movimiento_controller import MovimientosController
from Modulos.finanzas.finanzas_dto import FinanzasDTO
from Modulos.finanzas.finanzas_model import FinanzasModel
from Modulos.finanzas.reports.reports_numpy_finanzas import ReporteFinanzasNumpy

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
        self.vista.bt_reporte.clicked.connect(self.ver_facturas_vencidas)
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


    # -- VENTANAS VARIAS ----
    def abrir_registro_movimientos(self):
        self.controler_movimientos.iniciar_ventana_movimiento()
  

    # Reportes varios -----------------
    def ver_facturas_vencidas(self):
        hoy = date.today()
        reports = ReporteFinanzasNumpy(self.modelo.get_lista_completa(),  fecha_corte=hoy, parent=self.vista)
        reports.show()
        
