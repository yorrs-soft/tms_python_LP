

from typing import List

from app.api.unidades.repository import UnidadesRepository
from app.api.unidades.schemas import DataUnidades
from fastapi import Depends

class UnidadesService:
    def __init__(self, repo:UnidadesRepository=Depends()):
        self.unidades_repo = repo


    def lista_total_unidades(self)-> List[DataUnidades]:
        resultado = []
        data=  self.unidades_repo.total_unidades()

        for x in data:
            fila = DataUnidades(
                placa= x['placa'],
                tipo = x['tipo'],
                id_empresa= x['id_empresa'],
            )
            resultado.append(fila)

        return resultado


        