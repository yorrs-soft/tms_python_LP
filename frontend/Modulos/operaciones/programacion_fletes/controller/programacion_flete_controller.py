
from typing import TYPE_CHECKING

from Modulos.operaciones.detalle_viajes_programados import DetalleViajesProgramadosView
from PyQt5.QtWidgets import QFileDialog

from Modulos.consumo_apis_servidor.api_tms.api_programacion import ApiProgramacion
from Modulos.operaciones.programacion_fletes.dto.programacion_fletes_dto import ProgramacionFletesDTO
from Modulos.operaciones.programacion_fletes.models.programacion_flete_models import ProgramacionFleteModel
from Modulos.operaciones.programacion_fletes.programacion_excel import LeerProgramacionExcel
from generales.funcionesGenerales import seleccion_proceso
from generales.toolsutils.placas_autocompletado import PlacasAutoCompletado

if TYPE_CHECKING:
    from Modulos.operaciones.programacion_fletes.views.main_programacion_flete import MainProgramacionFlete


class ProgramacionFleteController:
    def __init__(self, modelo, parent:"MainProgramacionFlete") -> None:
        self.vista = parent
        self.modelo:ProgramacionFleteModel = modelo

        self.api = ApiProgramacion
        
    def iniciar_logica(self):
        self.cargar_eventos()
        self.cargar_datos_tabla()

        PlacasAutoCompletado(self.vista).generar_array_placas(
            self.guardar_placas
        )

    def cargar_eventos(self):
        self.vista.bt_importar_excel.clicked.connect(self.procesar_carga_excel)


    def procesar_carga_excel(self):
        ruta, _ = QFileDialog.getOpenFileName(
            self.vista, "Importar programación", "", "Excel (*.xlsx)"
        )
        if not ruta: return

        self.vista.ejecutar_api_con_modal(
            funcion_api=self.carga_excel_manual,
            callback_exito=self.procesar_importacion_completa,
            ruta=ruta,
        )

    def carga_excel_manual(self, ruta):
        datos_json = LeerProgramacionExcel(ruta).get_leer_excel(usuario="43665349")
        return self.api.importar_programaciones(datos_json)

    def procesar_importacion_completa(self, _datos):
        self.cargar_datos_tabla()

    def guardar_placas(self, placas: list[str]):
        tractos, acoplados = placas
        self.modelo.set_lista_tractos(tractos)
        self.modelo.set_lista_acoplados(acoplados)

    def cargar_datos_tabla(self):
        self.vista.ejecutar_api_con_modal(
            funcion_api= self.api.listar_flota_programaciones,
            callback_exito=self.procesar_response,
            mostrar_alerta_exito=False
        )

    def procesar_response(self, datos):
        if not datos: return

        data_parseada =self.modelo.parsea_sql_to_modelo(datos, columna_orden='fecha_programacion', modelo=ProgramacionFletesDTO)
        self.modelo.set_lista_completa(data_parseada)
        self.vista.llenar_tabla()


    # -- FUNCIONES MENU CONTEXTUAL ----------
    def eliminar_viaje(self):
        item = self.modelo.get_objeto_seleccionado()
        if not item: return

        if seleccion_proceso(self.vista, 'Eliminar viaje', '¿ Desea eliminar el registro seleccionado ?'):
            self.vista.ejecutar_api_con_modal(
                funcion_api= self.api.eliminar_viaje_programado,
                callback_exito=self.procesar_eliminacion,
                id_viaje = item.id_viaje
            )

    def procesar_eliminacion(self, data):
        pass

    # -------------------------------------
    def ver_detalle_viaje(self):
        try:
            self.ventana_detalle.close()
        except:
            pass

        self.ventana_detalle = DetalleViajesProgramadosView(self.modelo, self.vista)
        self.ventana_detalle.show()

