from decimal import Decimal

from fastapi import Depends

from app.api.clientes.excepciones import RucNoExiste
from app.api.clientes.repository import ClientesRepository

from .excepciones import (
    AbonoSuperaSaldo,
    BancoNoDisponible,
    DatosCobroInvalidos,
    FacturaDeOtroCliente,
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
    AplicacionCobroCreada,
    BancoListado,
    CobroCreado,
    FacturaCreada,
    FacturaDetalle,
    FacturaListado,
    EstadoCobro,
    FinanzasListado,
    GuiaParaFacturar,
    NuevaFactura,
    NuevoAbono,
    NuevoCobro,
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
        resumen = resumir_cobro(Decimal(fila["monto_total"]), total_cobrado)

        return FacturaDetalle(
            **fila,
            **resumen.model_dump(),
            viajes=viajes,
            abonos=abonos,
        )



    # FINANZAS ---------------------------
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
            resumen = self._resumir_abono(
                monto_total, total_anterior, datos.monto_cobrado
            )
            self._validar_usuario(datos.id_usuario)
            id_finanzas = self.repo.insertar_abono(id_factura, datos, resumen.estado_cobro)

            return AbonoCreado(
                **resumen.model_dump(),
                id_finanzas=id_finanzas,
                id_factura=id_factura,
                message="Abono registrado.",
            )


    # ok ----
    def listar_bancos_activos(self) -> list[BancoListado]:
        return [BancoListado.model_validate(fila) for fila in self.repo.listar_bancos_activos()]

    # ok -----
    def registrar_cobro(self, datos: NuevoCobro) -> CobroCreado:
        netos = self._calcular_netos_cobro(datos)

        try:
            facturas = {}
            for id_factura in sorted(netos):
                factura = self.repo.bloquear_factura_para_abono(id_factura)
                if factura is None:
                    raise FacturaNoExiste(f"La factura {id_factura} no existe.")

                if factura["ruc"] != datos.ruc:
                    raise FacturaDeOtroCliente(f"La factura {id_factura} pertenece a otro cliente.") 
                facturas[id_factura] = factura

            self._validar_usuario(datos.id_usuario)
            if datos.id_banco is not None and not self.repo.existe_banco_activo(datos.id_banco):
                raise BancoNoDisponible("El banco no existe o está inactivo.")

            resumenes = {
                item.id_factura: self._resumir_abono(
                    facturas[item.id_factura]["monto_total"],
                    self.repo.total_abonado(item.id_factura),
                    item.monto_cobrado,
                )
                for item in datos.facturas
            }

            id_cobro = self.repo.insertar_cobro(datos)
            abonos = []
            for item in datos.facturas:
                resumen = resumenes[item.id_factura]
                id_finanzas = self.repo.insertar_aplicacion_cobro(
                    id_cobro, datos, item, resumen.estado_cobro
                )
                abonos.append(AplicacionCobroCreada(
                    **resumen.model_dump(),
                    id_finanzas=id_finanzas,
                    id_factura=item.id_factura,
                    monto_cobrado=item.monto_cobrado,
                    monto_detraccion=item.monto_detraccion,
                    ajuste=item.ajuste,
                    total_neto=netos[item.id_factura],
                ))

            self.repo.confirmar_transaccion()
            
            return CobroCreado(
                id_cobro=id_cobro,
                monto_recibido=datos.monto_recibido,
                abonos=abonos,
                message="Cobro registrado.",
            )

        except Exception:
            if self.repo.db.in_transaction:
                self.repo.db.rollback()
            raise

    # ok ----
    @staticmethod
    def _calcular_netos_cobro(datos: NuevoCobro) -> dict[int, Decimal]:
        if datos.medio_pago == "BANCO" and datos.id_banco is None:
            raise DatosCobroInvalidos("Selecciona el banco de la operación.")
        if datos.medio_pago == "EFECTIVO" and datos.id_banco is not None:
            raise DatosCobroInvalidos("Un cobro en efectivo no debe tener banco.")

        netos = {}
        for item in datos.facturas:
            if item.id_factura in netos:
                raise DatosCobroInvalidos(f"La factura {item.id_factura} está repetida.")
            if item.monto_detraccion > item.monto_cobrado:
                raise DatosCobroInvalidos(
                    f"La detracción de la factura {item.id_factura} supera el monto aplicado."
                )
            neto = item.monto_cobrado - item.monto_detraccion + item.ajuste
            if neto < 0:
                raise DatosCobroInvalidos(f"El neto de la factura {item.id_factura} es negativo.")
            netos[item.id_factura] = neto

        total_neto = sum(netos.values(), Decimal("0.00"))

        if total_neto != datos.monto_recibido:
            raise DatosCobroInvalidos(
                f"El monto recibido ({datos.monto_recibido:.2f}) debe coincidir con "
                f"la suma neta aplicada ({total_neto:.2f})."
            )
        return netos

    @staticmethod
    def _resumir_abono(
        monto_total: Decimal, total_anterior: Decimal, monto_cobrado: Decimal
    ) -> ResumenCobro:
        saldo_anterior = monto_total - total_anterior
        if monto_cobrado > saldo_anterior:
            raise AbonoSuperaSaldo(
                f"El abono supera el saldo pendiente de {saldo_anterior:.2f}."
            )
        return resumir_cobro(monto_total, total_anterior + monto_cobrado)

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
