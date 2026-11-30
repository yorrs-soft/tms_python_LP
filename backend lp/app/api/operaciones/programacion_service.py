
from app.api.clientes.excepciones import RucNoExiste
from app.api.clientes.repository import ClientesRepository
from app.api.operaciones.excepciones import ConductorNoExiste, IdNoExiste, PlacaNoExiste, SoatVencido, ViajeConEstado, ViajeFacturado
from app.api.operaciones.repository import OperacionesRepository
from app.api.operaciones.schemas import NuevaProgramacion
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


    def registrar_nueva_programacion(self, datos_progr:NuevaProgramacion):
        if not self.cliente_repo.existe_ruc(datos_progr.ruc):
            raise RucNoExiste("El Ruc del cliente no existe")

        if not self.programacion_repo.existe_placa(datos_progr.tracto):
            raise PlacaNoExiste("La placa del tracto ingresada no existe")

        if not self.programacion_repo.existe_placa(datos_progr.acoplado):
            raise PlacaNoExiste("La placa del acoplado ingresada no existe")

        if not self.programacion_repo.existe_conductor(datos_progr.idConductor):
            raise ConductorNoExiste("La licencia ingresada no existe")

        if not self.programacion_repo.soat_esta_vencido(datos_progr.tracto):
            raise SoatVencido("Soat se encuentra vencido")

        nuevo_id = self.programacion_repo.guardar_flete(datos_progr)
        return {"mensaje": "Viaje programado con éxito", "id": nuevo_id}



    def eliminar_viaje(self, id_viaje):
        estado = self.programacion_repo.viaje_esta_programado(id_viaje) 
        if estado is None:
            raise IdNoExiste("El ID del viaje no existe en la BD")

        estados_dict = {
            2: "en Ruta", 
            3: "Finalizado", 
            4: "Cancelado", 
        }
        valor_estado = estados_dict.get(estado['estado'], '-')
    
        self.valida_viaje_facturado(id_viaje)

        if estado['estado'] in [2, 3, 4]:
            raise ViajeConEstado(f"El viaje no puede ser eliminado: \nYa se encuentra {valor_estado}")  

        eliminado = self.programacion_repo.eliminar_viaje(id_viaje)
        if eliminado == 0:
            raise IdNoExiste(" El Id del viaje no existe en la BD")

        return {'message': 'Programación eliminada'}
    

    def valida_viaje_facturado(self, id_viaje):
        data = self.programacion_repo.viaje_esta_facturado(id_viaje)
        if data:
            raise ViajeFacturado("El viaje ya se encuentra Facturado")
