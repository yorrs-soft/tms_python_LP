from typing import TYPE_CHECKING

from Modulos.consumo_apis_servidor.api_tms.api_clientes import ApiClientes
from Modulos.consumo_apis_servidor.api_tms.api_finanzas import ApiFinanzas
from Modulos.finanzas.finanzas_dto import FinanzasDTO
from Modulos.finanzas.finanzas_model import FinanzasModel
from Modulos.finanzas.views.lista_cuentas_por_cobrar_view import ListaCuentasPorCobrarView
from Modulos.finanzas.views.registro_movimientos import RegistroMovimientosView
from generales.funcionesGenerales import alerta, sinalerta

if TYPE_CHECKING:
    from Modulos.finanzas.views.finanzas_view import FinanzasView

class MovimientosController():
    def __init__(self, modelo: FinanzasModel, parent:'FinanzasView'):    
        self.parent_main = parent
        self.api_finanzas = ApiFinanzas
        self.api_clientes = ApiClientes()
        self.modelo = modelo
        self.vista = RegistroMovimientosView(self.modelo, parent)
    
    def iniciar_ventana_movimiento(self):
        self.vista.show()
        self.eventos()

    def eventos(self):
        self.vista.signal_ruc.connect(self.buscar_razon_social)
        self.vista.bt_lista.clicked.connect(self.abrir_cuentas_por_cobrar)



    # -- PROCESOS ----------------------
    # ----------------------------------

    def buscar_razon_social(self):
        self.parent_main.ejecutar_api_con_modal(
            funcion_api=self.api_clientes.get_informacion_por_ruc,
            callback_exito=self.procesar_busqueda,
            callback_error=self.procesar_error_busqueda,
            mostrar_alerta_exito=False,
            mostrar_alerta_error=False,
            ruc= self.vista.ruc.text().strip()
        )

    def procesar_busqueda(self, data):
        sinalerta(self.vista.ruc)
        
        if not data: return 
        razon_social = data.get('razon_social', '')
        self.vista.razon_social.setText(str(razon_social))
        self.vista.bt_lista.setEnabled(True)
        self.modelo.set_ruc(razon_social)


    def procesar_error_busqueda(self, data):
        alerta(self.vista.ruc)
        self.vista.razon_social.setText('')
        self.vista.bt_lista.setEnabled(False)

        self.modelo.set_ruc('')


    # -- VENTANAS VARIAS ---------------------
    # ----------------------------------------
    def abrir_cuentas_por_cobrar(self):
        if self.vista.combo_movi.currentIndex()== 0:
            self.ventana_cxc = ListaCuentasPorCobrarView(self.modelo, self.vista)
            self.ventana_cxc.show()
