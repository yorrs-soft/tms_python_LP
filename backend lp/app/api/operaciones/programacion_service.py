from app.api.clientes.excepciones import RucNoExiste
from app.api.clientes.repository import ClientesRepository
from app.api.operaciones.excepciones import (
    ConductorNoExiste,
    EstadoDesactualizado,
    EstadoNoExiste,
    IdNoExiste,
    PlacaNoExiste,
    UsuarioNoExiste,
    ViajeConEstado,
    ViajeFacturado,
)
from app.api.operaciones.repository import OperacionesRepository
from app.api.operaciones.schemas import CambioEstado, NuevaProgramacion
from app.helpers import convertir_placa_formato_estandar
from fastapi import Depends


class ProgramacionService:
    def __init__(
        self,
        repo: OperacionesRepository = Depends(),
        repo_clientes: ClientesRepository = Depends(),
    ):
        self.programacion_repo = repo
        self.cliente_repo = repo_clientes

    def lista_flota_programada(self):
        return self.programacion_repo.listar_flota_programada()

    def listar_monitoreo(self):
        return self.programacion_repo.listar_monitoreo()

    def listar_estados(self):
        return self.programacion_repo.listar_estados()

    def obtener_viaje(self, id_viaje: int):
        viaje = self.programacion_repo.obtener_viaje(id_viaje)
        if not viaje:
            raise IdNoExiste("El ID del viaje no existe en la BD")
        return self._detalle(viaje)

    def registrar_nueva_programacion(self, datos: NuevaProgramacion):
        tracto, acoplado = self._validar_referencias(datos)
        nuevo_id = self.programacion_repo.guardar_flete(datos, tracto, acoplado)
        return {"message": "Viaje programado con éxito", "id": nuevo_id}

    def actualizar_programacion(self, id_viaje: int, datos: NuevaProgramacion):
        viaje = self._viaje_editable(id_viaje)
        tracto, acoplado = self._validar_referencias(datos)
        self.programacion_repo.actualizar_flete(id_viaje, datos, tracto, acoplado)
        actualizado = self.programacion_repo.obtener_viaje(viaje["codigo_viaje"])
        return {
            "message": "Programación actualizada",
            **self._detalle(actualizado),
        }

    def eliminar_viaje(self, id_viaje: int):
        self._viaje_editable(id_viaje)
        eliminado = self.programacion_repo.eliminar_viaje(id_viaje)
        if eliminado == 0:
            raise IdNoExiste("El ID del viaje no existe en la BD")
        return {"message": "Programación eliminada"}

    def cambiar_estado(self, datos: CambioEstado):
        viaje = self.programacion_repo.obtener_viaje(datos.codigo_viaje)
        if not viaje:
            raise IdNoExiste("El ID del viaje no existe en la BD")

        if viaje["estado"].strip().upper() != datos.estado_anterior.strip().upper():
            raise EstadoDesactualizado("El estado del viaje cambió. Actualiza la lista")

        nuevo = self.programacion_repo.existe_estado(datos.estado)
        if not nuevo:
            raise EstadoNoExiste("El estado indicado no existe")

        if viaje["estado_programacion"] == datos.estado:
            return {"message": "El viaje ya se encuentra en ese estado", "estado": nuevo["nombre"]}

        self.programacion_repo.cambiar_estado(
            datos.codigo_viaje,
            datos.estado,
            viaje["estado"],
            nuevo["nombre"],
            viaje["id_usuario"],
        )
        return {
            "message": "Estado actualizado",
            "codigo_viaje": datos.codigo_viaje,
            "estado": nuevo["nombre"],
        }

    def _validar_referencias(self, datos: NuevaProgramacion):
        if not self.cliente_repo.existe_ruc(datos.ruc):
            raise RucNoExiste("El RUC del cliente no existe")

        tracto = convertir_placa_formato_estandar(datos.tracto.strip().upper())
        acoplado = convertir_placa_formato_estandar(datos.acoplado.strip().upper())

        if not self.programacion_repo.existe_placa(tracto):
            raise PlacaNoExiste("La placa del tracto ingresada no existe")

        if not self.programacion_repo.existe_placa(acoplado):
            raise PlacaNoExiste("La placa del acoplado ingresada no existe")

        if not self.programacion_repo.existe_conductor(datos.idConductor):
            raise ConductorNoExiste("El DNI del conductor no existe")

        if not self.programacion_repo.existe_usuario(datos.usuario):
            raise UsuarioNoExiste("El usuario indicado no existe")

        return tracto, acoplado

    def _viaje_editable(self, id_viaje: int):
        viaje = self.programacion_repo.obtener_viaje(id_viaje)
        if not viaje:
            raise IdNoExiste("El ID del viaje no existe en la BD")

        self._validar_no_facturado(id_viaje)

        if viaje["estado"] != "PROGRAMADO":
            raise ViajeConEstado(
                f"El viaje no puede modificarse: ya se encuentra {viaje['estado']}"
            )
        return viaje

    def _validar_no_facturado(self, id_viaje: int):
        if self.programacion_repo.viaje_esta_facturado(id_viaje):
            raise ViajeFacturado("El viaje ya se encuentra facturado")

    def _detalle(self, viaje: dict):
        return {
            "ruc": viaje["ruc"],
            "fechaProgramacion": viaje["fechaProgramacion"],
            "tracto": viaje["tracto"],
            "acoplado": viaje["acoplado"],
            "idConductor": viaje["idConductor"],
            "origen": viaje["origen"],
            "destino": viaje["destino"],
            "detalle": viaje["detalle"],
            "montoFlete": viaje["montoFlete"],
        }
