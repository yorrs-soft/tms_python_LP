from Modulos.consumo_apis_servidor.api_tms.api_factura import ApiFactura
from Modulos.facturacion.facturas.facturas_dto import (
    FacturaCreadaDTO,
    FacturaDetalleDTO,
    FacturaDTO,
    NuevaFacturaDTO,
)
from Modulos.facturacion.facturas.facturas_model import FacturasModel
from Modulos.facturacion.facturas.views.registro import RegistroView


class ConsultaFacturasController:
    def __init__(self, modelo: FacturasModel, parent):
        self.modelo = modelo
        self.vista = parent
        self.api_factura = ApiFactura

    def iniciar_logica(self):
        self.cargar_datos_tabla()
        self.eventos()


    def eventos(self):
        self.vista.bt_nuevo.clicked.connect(self.abrir_nuevo_registro)
        
    def cargar_datos_tabla(self):
        self.vista.ejecutar_api_con_modal(
            funcion_api=self.api_factura.listar_facturas,
            callback_exito=self.procesar_listado,
            mostrar_alerta_exito=False,
        )

    def procesar_listado(self, datos):
        if not datos: return
        
        data_parseada =self.modelo.parsea_sql_to_modelo(datos, modelo=FacturaDTO)
        self.modelo.set_lista_completa(data_parseada)
        self.vista.llenar_tabla()


    def cargar_detalle(self, id_factura: int, al_cargar=None, al_fallar=None):
        def procesar_detalle(datos):
            detalle = FacturaDetalleDTO.desde_sql(datos)
            self.modelo.set_detalle(detalle)
            if al_cargar is not None:
                al_cargar(detalle)

        self.vista.ejecutar_api_con_modal(
            funcion_api=self.api_factura.obtener_factura,
            callback_exito=procesar_detalle,
            callback_error=al_fallar,
            mostrar_alerta_exito=False,
            id_factura=id_factura,
        )


      # -- REGISTRO FACTURA ----
    def abrir_nuevo_registro(self):
        self.ventana_nueva = RegistroView(self.modelo, self.vista)
        self.ventana_nueva.show()


# class FacturasController(ConsultaFacturasController):
#     def registrar_factura(self, factura: NuevaFacturaDTO, al_guardar=None, al_fallar=None):
#         def procesar_alta(datos):
#             creada = FacturaCreadaDTO.desde_sql(datos)
#             if al_guardar is not None:
#                 al_guardar(creada)

#         self.vista.ejecutar_api_con_modal(
#             funcion_api=self.api_factura.registrar_factura,
#             callback_exito=procesar_alta,
#             callback_error=al_fallar,
#             datos_json=factura.a_json(),
#         )
