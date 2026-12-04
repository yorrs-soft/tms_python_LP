
from datetime import date

from app.api.clientes.excepciones import RucNoExiste
from app.api.clientes.repository import ClientesRepository
from app.api.operaciones.excepciones import (ConductorNoExiste, GuiasNoCargadas, IdNoExiste, PlacaNoExiste, RevisionTecnicaVencida, 
    SoatVencido, ViajeConEstado, ViajeFacturado)
from app.api.operaciones.repository import OperacionesRepository
from app.api.operaciones.schemas import (
    CambioEstado,
    ImportarProgramaciones,
    NuevaIncidencia,
    NuevaProgramacion,
)
from fastapi import Depends


class ProgramacionService:
    def __init__(self,  
        repo:OperacionesRepository=Depends(), 
        repo_clientes:ClientesRepository=Depends()
        ):
        self.programacion_repo = repo
        self.cliente_repo = repo_clientes

    def lista_flota_programada(self):
        return self.programacion_repo.listar_flota_programada() 

    def lista_flota_monitoreo(self):
        return self.programacion_repo.get_lista_monitoreo()

    def lista_estados_programacion(self):
        return self.programacion_repo.get_lista_estados_programacion()

    def registrar_nueva_programacion(self, datos_progr:NuevaProgramacion):
        self._validar_nueva_programacion(datos_progr)
        nuevo_id = self.programacion_repo.guardar_flete(datos_progr)
        return {"mensaje": "Viaje programado con éxito", "id": nuevo_id}

    def importar_programaciones(self, lote: ImportarProgramaciones) -> dict:
        repo = self.programacion_repo
        try:
            for fila in lote.programaciones:
                try:
                    self._validar_nueva_programacion(fila)
                except (
                    RucNoExiste, PlacaNoExiste, ConductorNoExiste,
                    SoatVencido, RevisionTecnicaVencida,
                ) as exc:
                    raise type(exc)(f"Fila {fila.fila_excel}: {exc}") from exc

            cantidad = repo.guardar_fletes(lote.programaciones)
            repo.confirmar_transaccion()
        except Exception:
            if repo.db.in_transaction:
                repo.db.rollback()
            raise

        return {
            "message": f"Programaciones importadas: {cantidad}.",
            "cantidad": cantidad,
        }

    def _validar_nueva_programacion(self, datos_progr: NuevaProgramacion) -> None:
        if not self.cliente_repo.existe_ruc(datos_progr.ruc):
            raise RucNoExiste("El Ruc del cliente no existe")

        if not self.programacion_repo.existe_placa(datos_progr.tracto):
            raise PlacaNoExiste("La placa del tracto ingresada no existe")

        if not self.programacion_repo.existe_placa(datos_progr.acoplado):
            raise PlacaNoExiste("La placa del acoplado ingresada no existe")

        if not self.programacion_repo.existe_conductor(datos_progr.idConductor):
            raise ConductorNoExiste("El dni ingresado no existe")

        self.valida_vigencia_soat_revision_tecnica(datos_progr.tracto)

    def eliminar_viaje(self, id_viaje):
        estado = self.programacion_repo.viaje_esta_programado(id_viaje) 
        if estado is None:
            raise IdNoExiste("El ID del viaje no existe en la BD")

        estados_dict = {
            2: "en Ruta", 
            3: "Finalizado", 
            4: "Cancelado", 
        }

        valor_estado = estados_dict.get(estado['estado'], '-') #type:ignore
    
        self.valida_viaje_facturado(id_viaje)

        if estado['estado'] in [2, 3, 4]: 
            raise ViajeConEstado(f"El viaje no puede ser eliminado: \nYa se encuentra {valor_estado}")  

        eliminado = self.programacion_repo.eliminar_viaje(id_viaje)
        if eliminado == 0:
            raise IdNoExiste(" El Id del viaje no existe en la BD")

        return {'message': 'Programación eliminada'}
    


    # -- VALIDACIONES ----------------------------
    # --------------------------------------------
    def valida_vigencia_soat_revision_tecnica(self, placa):
        fila = self.programacion_repo.get_documentos_unidad(placa)
        hoy = date.today()  

        documentos = {
            "fecha_soat": ("El SOAT", SoatVencido),
            "fecha_revision_tecnica": ("La revisión técnica", RevisionTecnicaVencida ),
        }

        for campo, (nombre, excepcion) in documentos.items():
            valor = fila.get(campo)
            if not isinstance(valor, str):
                raise excepcion(f"{nombre} no tiene una fecha de vencimiento registrada.")

            vencimiento = date.fromisoformat(valor)
            if vencimiento <= hoy:
                estado = "vence hoy" if vencimiento == hoy else "ya venció"
                raise excepcion(f"{nombre} {estado}. Regularice su renovación.")


    def valida_viaje_facturado(self, id_viaje):
        data = self.programacion_repo.viaje_esta_facturado(id_viaje)
        if data:
            raise ViajeFacturado("El viaje ya se encuentra Facturado")


    # -- ESTADOS ----------------------
    # ---------------------------------
    def guardar_cambio_estado(self, datos: CambioEstado):
        transiciones = {
            1: {2,  4},  
            2: {3},        
        }

        if datos.estado not in transiciones.get(datos.estado_anterior, ()):
            raise ViajeConEstado("El cambio de estado solicitado no está permitido.")

        # if not self.programacion_repo.existe_guias_por_codigo_viaje(datos.codigo_viaje):
        #     raise GuiasNoCargadas("Viaje no tiene guias asignadas")
    
        filas = self.programacion_repo.guardar_cambio_estado(datos)

        if filas == 0:
            viaje = self.programacion_repo.viaje_esta_programado(datos.codigo_viaje)

            if viaje is None:
                raise IdNoExiste("El viaje no existe.")

            if viaje["estado"] != datos.estado:
                raise ViajeConEstado(
                    "Otro usuario cambió el estado del viaje. Actualiza la lista."
                )

        return {"message": "Estado de programación guardado"}


    # -- INCICENCIAS-------------------------------
    # ---------------------------------------------
    def agregar_incidencia(self, datos:NuevaIncidencia):
        codigo_viaje = datos.codigo_viaje

        try:
            if not self.programacion_repo.existe_viaje_por_codigo(codigo_viaje):
                raise IdNoExiste("El ID del viaje no existe en la BD")
    
            self.programacion_repo.agregar_incidencias(datos)
            cantidad = self.programacion_repo.contar_incidencias(codigo_viaje)

            self.programacion_repo.modificar_cantidad_incidencias(codigo_viaje, cantidad)

            self.programacion_repo.confirmar_transaccion()

            return {
                "message": "Incidencia agregada correctamente",
                "codigo_viaje": codigo_viaje,
                "cantidad_incidencias": cantidad,
            }

        except Exception:
            if self.programacion_repo.db.in_transaction:
                self.programacion_repo.db.rollback()
            raise
