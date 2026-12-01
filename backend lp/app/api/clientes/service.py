

from app.api.clientes.excepciones import RucConProgramacion, RucNoExiste
from app.api.clientes.repository import ClientesRepository
from fastapi import Depends

class ClientesService:
    def __init__(self, repo:ClientesRepository=Depends()):
        self.cliente_repo = repo


    def buscar_razon_social(self, placa:str)-> str:
        resultado = self.cliente_repo.buscar_razon_social(placa)

        if not resultado:
            raise RucNoExiste("Ruc no encontrado en la BD")

        return resultado

    def eliminar_cliente(self, ruc:str):
        if self.cliente_repo.ruc_tiene_liquidaciones(ruc):
            raise RucConProgramacion("El Ruc ya se encuentra asociado a una programación")

        eliminado = self.cliente_repo.eliminar_ruc(ruc)
        if eliminado == 0:
            raise RucNoExiste(" El Ruc no existe en la BD")

        return {'message': 'Ruc eliminado correctamente'}