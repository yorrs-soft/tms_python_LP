from typing import TYPE_CHECKING

from Modulos.consumo_apis_servidor.api_tms.api_clientes import ApiClientes
from Modulos.consumo_apis_servidor.api_tms.api_finanzas import ApiFinanzas
from Modulos.finanzas.finanzas_dto import FacturasPendientesDTO
from Modulos.finanzas.finanzas_model import FinanzasModel
from Modulos.finanzas.views.lista_cuentas_por_cobrar_view import ListaCuentasPorCobrarView
from Modulos.finanzas.views.registro_movimientos import RegistroMovimientosView
from generales.funcionesGenerales import alerta, sinalerta, valida_campos_vacios

if TYPE_CHECKING:
    from Modulos.finanzas.views.finanzas_view import FinanzasView

class MovimientosController():
    def __init__(self, modelo: FinanzasModel, parent:'FinanzasView'):    
        self.parent_main = parent
        self.api_finanzas = ApiFinanzas
        self.api_clientes = ApiClientes()
        self.modelo = modelo

        
    def iniciar_ventana_movimiento(self):
        self.vista = RegistroMovimientosView(self.modelo, self.parent_main)
        self.vista.show()
        self.vista.cargar_bancos()
        self.eventos()

    def eventos(self):
        self.vista.signal_ruc.connect(self.buscar_razon_social)
        self.vista.bt_lista.clicked.connect(self.abrir_cuentas_por_cobrar)
        self.vista.bt_guardar.clicked.connect(self.guardar_operacion)


    # -- PROCESOS ----------------------
    # ----------------------------------
    def buscar_razon_social(self):
        self.vista.ejecutar_api_con_modal(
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
        ruc = data.get('ruc', '0')
        self.vista.razon_social.setText(str(razon_social))
        self.vista.bt_lista.setEnabled(True)
        self.modelo.set_ruc(ruc)


    def procesar_error_busqueda(self, data):
        alerta(self.vista.ruc)
        self.vista.razon_social.setText('')
        self.vista.bt_lista.setEnabled(False)

        self.modelo.set_ruc('0')


    # -- VENTANAS VARIAS ---------------------
    # ----------------------------------------
    def abrir_cuentas_por_cobrar(self):
        if self.vista.combo_movi.currentIndex()== 0:
            self.vista_por_cobrar = ListaCuentasPorCobrarView(self.modelo, self.vista)
            self.vista_por_cobrar.signal_procesar_seleccionados.connect(self.recibir_facturas_seleccionadas)
            self.vista_por_cobrar.show()


    # -- PENDIENTES DE COBRAR -------------------------------
    # -------------------------------------------------------
    def recibir_facturas_seleccionadas(self, data:list[FacturasPendientesDTO], total_seleccionados: str):
        if not data: return

        self.vista.bt_guardar.setEnabled(True)
        
        lista = []
        for x in data:
            lista.append(
                {
                "numero_factura": x.numero_factura,
                "total_cobrado": x.total_cobrado,
                "total_detraccion": x.monto_detraccion,
                "otros_descuentos": x.descuentos,
                "detalle": '-',
                "total_neto": x.total_saldo_visual,
                }    
            )

        self.vista.llenar_tabla(lista)
        self.vista.label_lotes.setText(str(total_seleccionados))


    # -- PROCESAR GUARDADO INFORMACION ------------
    def guardar_operacion(self):
        if valida_campos_vacios(self.parent_main, [self.vista.frame_7, self.vista.frame_3]): return

        formulario = self.vista.get_data_formulario() 
        if formulario["medio_pago"] == "BANCO" and formulario["id_banco"] is None:
            self.vista.mostrar_advertencia("Selecciona el banco de la operación.")
            return

        lista_facturas = []
        for x in self.modelo.lista_seleccionados:
            lista_facturas.append(
                {
                    "id_factura": x.id_factura,
                    "monto_cobrado": str(x.total_cobrado),
                    "monto_detraccion": str(x.monto_detraccion),
                    "ajuste": str(x.descuentos),
                    "concepto_ajuste": "--"
                })

        data_json = {
           **formulario,
           "id_usuario": 43665349,
            "facturas": lista_facturas
          } 

        # Consumimos api ---
        self.vista.ejecutar_api_con_modal(
            funcion_api=self.api_finanzas.registrar_cobro_facturas,
            callback_exito=self.procesar_registro_facturas,
            data_json= data_json
        )


    def procesar_registro_facturas(self, data):
        self.modelo.limpiar_listas()
        self.vista.close()
