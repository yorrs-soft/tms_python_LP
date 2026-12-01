from app.api.clientes.excepciones import RucConProgramacion, RucDuplicado, RucNoExiste
from app.api.clientes.repository import ClientesRepository
from app.api.clientes.schemas import ClienteIn
from fastapi import Depends


class ClientesService:
    def __init__(self, repo: ClientesRepository = Depends()):
        self.cliente_repo = repo

    def listar(self, filtro: str = ""):
        return self.cliente_repo.listar(filtro)

    def buscar_razon_social(self, ruc: str):
        cliente = self._obtener(ruc)
        # La programación lee razon_social; el mantenimiento de clientes lee razonSocial.
        cliente["razon_social"] = cliente["razonSocial"]
        return cliente

    def crear(self, datos: ClienteIn):
        if self.cliente_repo.existe_ruc(datos.ruc):
            raise RucDuplicado("El RUC ya está registrado")

        self.cliente_repo.crear(datos)
        return {
            "message": "Cliente registrado correctamente",
            **self.buscar_razon_social(datos.ruc),
        }

    def actualizar(self, ruc: str, datos: ClienteIn):
        self._obtener(ruc)
        self.cliente_repo.actualizar(ruc, datos)
        return self.buscar_razon_social(ruc)

    def eliminar_cliente(self, ruc: str):
        self._obtener(ruc)

        if self.cliente_repo.ruc_tiene_programacion(ruc):
            raise RucConProgramacion("El RUC ya se encuentra asociado a una programación")

        if self.cliente_repo.ruc_tiene_facturas(ruc):
            raise RucConProgramacion("El RUC ya se encuentra asociado a facturas")

        eliminado = self.cliente_repo.eliminar(ruc)
        if eliminado == 0:
            raise RucNoExiste("El RUC no existe en la BD")

        return {"message": "Cliente eliminado correctamente"}

    def _obtener(self, ruc: str):
        cliente = self.cliente_repo.buscar_por_ruc(ruc)
        if not cliente:
            raise RucNoExiste("RUC no encontrado en la BD")
        return cliente
