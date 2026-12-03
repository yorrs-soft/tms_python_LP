from decimal import Decimal

from fastapi import Depends

from app.api.clientes.excepciones import RucNoExiste
from app.api.clientes.repository import ClientesRepository

from .excepciones import (
    AbonoSuperaSaldo,
    FacturaDuplicada,
    FacturaExiste,
    FacturaNoExiste,
    MontoFacturaNoCoincide,
    UsuarioNoExiste,
    ViajesDeOtroCliente,
    ViajesNoExisten,
    ViajesYaFacturados,
)
from .repository import FinanzasRepository
from .schemas import (
    AbonoCreado,
    AbonoRegistrado,
    FacturaCreada,
    FacturaDetalle,
    FacturaListado,
    EstadoCobro,
    FinanzasListado,
    GuiaParaFacturar,
    NuevaFactura,
    NuevoAbono,
    ResumenCobro,
    ViajeFactura,
    ViajePendienteFactura,
)


def resumir_cobro(monto_total: Decimal, total_cobrado: Decimal) -> ResumenCobro:
    saldo = monto_total - total_cobrado

    estado: EstadoCobro
    if total_cobrado == 0:
        estado = "PENDIENTE"
    elif saldo > 0:
        estado = "PARCIAL"
    else:
        estado = "COBRADO"

    return ResumenCobro(
        total_cobrado=total_cobrado,
        saldo_pendiente=saldo,
        estado_cobro=estado,
    )


class FinanzasService:
    def __init__(self,
            repo_cliente:ClientesRepository=Depends(),
            repo: FinanzasRepository = Depends()):
        self.repo = repo
        self.repo_cliente = repo_cliente

    # ok ----
    def registrar_factura(self, datos: NuevaFactura) -> FacturaCreada:
        try:    
            self.validacion_creacion_factura(datos)

            id_factura = self.repo.insertar_factura(datos)
            self.repo.asociar_viajes(id_factura, datos.viajes)

            respuesta = FacturaCreada(
                id_factura=id_factura,
                numero_factura=datos.numero_factura,
                viajes=datos.viajes,
                message="Factura registrada correctamente",
            )

            self.repo.confirmar_transaccion()
            return respuesta

        except Exception:
            if self.repo.db.in_transaction:
                self.repo.db.rollback()
            raise

    # ok --
    def validacion_creacion_factura(self, datos:NuevaFactura):
        codigos = [viaje.codigo_viaje for viaje in datos.viajes]

        total_viajes = sum(
            (viaje.importe for viaje in datos.viajes),
            Decimal("0.00"),
        )

        if total_viajes != datos.monto_total:
            raise MontoFacturaNoCoincide(
                "La suma de los importes por viaje debe coincidir con el total."
            )

        viajes = self.repo.obtener_viajes_para_facturar(codigos)
        viajes_por_codigo = {int(viaje["codigo_viaje"]): viaje for viaje in viajes}

        faltantes = [
            str(codigo) for codigo in codigos
            if codigo not in viajes_por_codigo
        ]
        if faltantes:
            raise ViajesNoExisten(f"Viajes no encontrados: {', '.join(faltantes)}.")

        de_otro_cliente = [
            str(codigo) for codigo, viaje in viajes_por_codigo.items()
            if viaje["ruc"] != datos.ruc
        ]
        if de_otro_cliente:
            raise ViajesDeOtroCliente(
                f"Estos viajes pertenecen a otro cliente: {', '.join(de_otro_cliente)}."
            )

        facturados = self.repo.obtener_codigos_facturados(codigos)

        if facturados:
            detalle = ", ".join(str(codigo) for codigo in sorted(facturados))
            raise ViajesYaFacturados(f"Estos viajes ya están facturados: {detalle}.")

        if self.repo.factura_existe(datos.numero_factura):
            raise FacturaDuplicada("El número de factura ya existe.")

        self._validar_usuario(datos.id_usuario)


    # ok ---
    def listar_facturas( self) -> list[FacturaListado]:
        facturas = []
        data =  self.repo.listar_facturas()
        for x in data:
            facturas.append(FacturaListado.model_validate(x))

        return facturas

        # facturas = []
        # for fila in self.repo.listar_facturas(ruc, limite, offset):
        #     resumen = resumir_cobro(fila["monto_total"], fila["total_cobrado"])
        #     facturas.append(FacturaListado.model_validate(fila | resumen.model_dump()))
        # return facturas

    def obtener_factura(self, id_factura: int) -> FacturaDetalle:
        fila = self.repo.obtener_factura(id_factura)
        if fila is None:
            raise FacturaNoExiste("La factura no existe.")

        viajes = [
            ViajeFactura.model_validate(viaje)
            for viaje in self.repo.obtener_viajes_factura(id_factura)
        ]
        abonos = [
            AbonoRegistrado.model_validate(abono)
            for abono in self.repo.listar_abonos(id_factura)
        ]
        total_cobrado = sum(
            (abono.monto_cobrado for abono in abonos if abono.estado_cobro != "PENDIENTE"),
            start=Decimal("0.00"),
        )
        resumen = resumir_cobro(fila["monto_total"], total_cobrado)

        return FacturaDetalle(
            **fila,
            **resumen.model_dump(),
            viajes=viajes,
            abonos=abonos,
        )



    # FINANNZAS ---------------------------
    # -------------------------------------
    def listar_facturas_finanzas(self)-> list[FinanzasListado]:
        finanzas = []
        data = self.repo.listar_facturas_finanzas()
        for x in data:
            finanzas.append(FinanzasListado.model_validate(x))
        return finanzas

    def listar_facturas_finanzas_pendientes(self, ruc:str):
        return self.repo.listar_facturas_finanzas_pendientes(ruc)
    

    def registrar_abono(self, id_factura: int, datos: NuevoAbono) -> AbonoCreado:
        with self.repo.transaccion():
            factura = self.repo.bloquear_factura_para_abono(id_factura)
            if factura is None:
                raise FacturaNoExiste("La factura no existe.")

            monto_total = factura["monto_total"]
            total_anterior = self.repo.total_abonado(id_factura)
            saldo_anterior = monto_total - total_anterior

            if datos.monto_cobrado > saldo_anterior:
                raise AbonoSuperaSaldo(
                    f"El abono supera el saldo pendiente de {saldo_anterior:.2f}."
                )

            self._validar_usuario(datos.id_usuario)
            resumen = resumir_cobro(monto_total, total_anterior + datos.monto_cobrado)
            id_finanzas = self.repo.insertar_abono(id_factura, datos, resumen.estado_cobro)

            return AbonoCreado(
                **resumen.model_dump(),
                id_finanzas=id_finanzas,
                id_factura=id_factura,
                message="Abono registrado.",
            )

    # ok --
    def _validar_usuario(self, id_usuario: int) -> None:
        if not self.repo.existe_usuario(id_usuario):
            raise UsuarioNoExiste("El usuario no existe.")


    # -- GUIAS PDTES PARA ASOCIAR A FACTURA ----
    def listar_viajes_pendientes(self, ruc: str):
        valor_ruc = self.repo_cliente.buscar_por_ruc(ruc) 
        if not valor_ruc:
            raise RucNoExiste("El ruc no existe en la BD")

        viajes = self.repo.listar_viajes_pendientes(ruc)
        return {"viajes":viajes, "valor_ruc":valor_ruc}
        