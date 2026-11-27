from typing import TYPE_CHECKING

from Modulos.consumo_apis_servidor.api_tms.api_unidades import ApiUnidades
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (QCompleter)



class PlacasAutoCompletado():
    def __init__(self, parent=None):
        self.parent_main = parent
        
    def generar_array_placas(self, al_cargar):
        if not self.parent_main : return

        api = ApiUnidades
        self.parent_main.ejecutar_api_con_modal(
            funcion_api= api.listar_unidades,
            callback_exito=lambda data: al_cargar( self.procesar_lista_placas(data) ),
            mostrar_alerta_exito=False,
        )
    

    def procesar_lista_placas(self, data):
        lista_tracto = []
        lista_acoplado = []
        arry_tracto = ['TRACTO', 'FURGON/PORTER', 'CAMION', 'CAMIONETA']

        for x in data:
            if x['tipo'] in arry_tracto:
                lista_tracto.append(x['placa'])
            else:
                lista_acoplado.append(x['placa'])

        return lista_tracto, lista_acoplado


    def completar_qlines(self, array, elemento):
        completer = QCompleter(array)
        completer.setCaseSensitivity(Qt.CaseInsensitive)
        elemento.setCompleter(completer)


# class MainPlacasAutocompletado():
#     def __init__(self) -> None:
#         self.lista_placas = []
        
#     def set_placas_to_qline(self, array_qline):
#         completar = autoCompletado()
#         tracto, acoplados = completar.generar_array_placas()

#         if not isinstance(array_qline, list):
#             array_qline = [array_qline]

#         join_placas = tracto + acoplados
            
#         for x in array_qline:
#             completar.completar_qlines(join_placas, x)

#         self.lista_placas = join_placas

#     def get_placas_to_qline(self):
#         completar = autoCompletado()
#         tracto, acoplados = completar.generar_array_placas()
        
#         return tracto, acoplados        


    