from decimal import Decimal

from fastapi import Depends

from .excepciones import (
    AbonoSuperaSaldo,
    FacturaExiste,
    FacturaNoExiste,
    UsuarioNoExiste,
    ViajesDeOtroCliente,
    ViajesNoExisten,
)
from .repository import FinanzasRepository
from .schemas import (
    AbonoCreado,
    AbonoRegistrado,
    FacturaCreada,
    FacturaDetalle,
    FacturaListado,
    EstadoCobro,
    NuevaFactura,
    NuevoAbono,
    ResumenCobro,
    ViajeFactura,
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
    def __init__(self, repo: FinanzasRepository = Depends()):
        self.repo = repo

    def registrar_factura(self, datos: NuevaFactura) -> FacturaCreada:
        with self.repo.db:
            codigos = [viaje.codigo_viaje for viaje in datos.viajes]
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
                codigos = ", ".join(de_otro_cliente)
                raise ViajesDeOtroCliente(f"Estos viajes pertenecen a otro cliente: {codigos}.")

            if not self.repo.factura_existe(NuevaFactura.numero_factura):
                raise FacturaExiste("El número de factura ya existe.")

            self._validar_usuario(datos.id_usuario)

            id_factura = self.repo.insertar_factura(datos)
            self.repo.asociar_viajes(id_factura, datos.viajes)

            return FacturaCreada(
                id_factura=id_factura,
                numero_factura=datos.numero_factura,
                viajes=datos.viajes,
                message="Factura registrada.",
            )



        # with self.repo.transaccion():
        #     viajes = self.repo.obtener_viajes_para_facturar(codigos)
        #     viajes_por_codigo = {int(viaje["codigo_viaje"]): viaje for viaje in viajes}

        #     faltantes = [
        #         str(codigo) for codigo in codigos
        #         if codigo not in viajes_por_codigo
        #     ]
        #     if faltantes:
        #         raise ViajesNoExisten(f"Viajes no encontrados: {', '.join(faltantes)}.")

        #     de_otro_cliente = [
        #         str(codigo) for codigo, viaje in viajes_por_codigo.items()
        #         if viaje["ruc"] != datos.ruc
        #     ]
        #     if de_otro_cliente:
        #         codigos = ", ".join(de_otro_cliente)
        #         raise ViajesDeOtroCliente(f"Estos viajes pertenecen a otro cliente: {codigos}.")

        #     self._validar_usuario(datos.id_usuario)
        #     id_factura = self.repo.insertar_factura(datos)
        #     self.repo.asociar_viajes(id_factura, datos.viajes)

        #     return FacturaCreada(
        #         id_factura=id_factura,
        #         numero_factura=datos.numero_factura,
        #         viajes=datos.viajes,
        #         message="Factura registrada.",
        #     )

    def listar_facturas(
        self, ruc: str | None, limite: int, offset: int
    ) -> list[FacturaListado]:
        facturas = []
        for fila in self.repo.listar_facturas(ruc, limite, offset):
            resumen = resumir_cobro(fila["monto_total"], fila["total_cobrado"])
            facturas.append(FacturaListado.model_validate(fila | resumen.model_dump()))
        return facturas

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

    def _validar_usuario(self, id_usuario: int) -> None:
        if not self.repo.existe_usuario(id_usuario):
            raise UsuarioNoExiste("El usuario no existe.")
