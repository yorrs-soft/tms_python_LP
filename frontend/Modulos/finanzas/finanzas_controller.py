from Modulos.consumo_apis_servidor.api_tms.api_finanzas import ApiFinanzas
from Modulos.facturacion.facturas.facturas_controller import ConsultaFacturasController
from Modulos.facturacion.facturas.facturas_model import FacturasModel
from Modulos.finanzas.finanzas_dto import AbonoCreadoDTO, NuevoAbonoDTO


class FinanzasController(ConsultaFacturasController):
    def __init__(self, modelo: FacturasModel, parent):
        super().__init__(modelo, parent)
        self.api_finanzas = ApiFinanzas

    def registrar_abono(
        self, id_factura: int, abono: NuevoAbonoDTO, al_guardar=None, al_fallar=None
    ):
        def procesar_abono(datos):
            creado = AbonoCreadoDTO.desde_sql(datos)
            if al_guardar is not None:
                al_guardar(creado)

        self.vista.ejecutar_api_con_modal(
            funcion_api=self.api_finanzas.registrar_abono,
            callback_exito=procesar_abono,
            callback_error=al_fallar,
            id_factura=id_factura,
            datos_json=abono.a_json(),
        )
