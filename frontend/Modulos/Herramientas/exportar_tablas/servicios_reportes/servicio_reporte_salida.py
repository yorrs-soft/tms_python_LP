
from typing import TYPE_CHECKING
from Modulos.Almacen.inventario.daos.salidas_dao import SalidasDAO
from Modulos.Almacen.inventario.reportes.salidas.report_salidas_simple import ReportSalidasSimplificado
from Modulos.Herramientas.exportar_tablas.utils_reportes import construir_tarea_excel

if TYPE_CHECKING:
    from principal import Principal


class ServicioReportesSalida:
    @staticmethod
    def lanzar_reporte_asiento(item_id, array_cabecera, app_principal:'Principal'):
        info_usuario = ServicioReportesSalida._ejecutar_consulta_usuarios(item_id)
        mis_kwargs = {
            "rst_cabecera": array_cabecera,
            "info_usuario": info_usuario,    
        }

        tarea = construir_tarea_excel(
            funcion_consulta=ServicioReportesSalida._ejecutar_consulta_asiento,
            args_consulta=(item_id, ),
            clase_reporte=ReportSalidasSimplificado,
            kwargs_reporte=mis_kwargs
        )

        app_principal.ejecutar_reporte_en_hilo(tarea)

    @staticmethod
    def _ejecutar_consulta_asiento(item_id):
        # 1. El servicio usa su propio DAO para no depender del módulo que lo llamó
        dao_salidas = SalidasDAO() 
        rst_detalle = dao_salidas.get_detalle_asiento_report((item_id,)) or []
        dao_salidas.cerrar_conexion()

        if not rst_detalle:
            return None 

        # 3. Limpiamos la lista
        # lista_detalle = [x[:-2] for x in rst_detalle]

        return rst_detalle

    @staticmethod
    def _ejecutar_consulta_usuarios(item_id):
        dao_salidas = SalidasDAO()
        rst_info = dao_salidas.informacion_usuario_salidas((item_id, ))
        dao_salidas.cerrar_conexion()
        
        usuario, fecha, hora = ServicioReportesSalida.formato_fecha_hora(rst_info)
        return usuario, fecha, hora

    @staticmethod
    def formato_fecha_hora(data_users):
        try:
            usuario = data_users[0]
            fecha_str = data_users[1].strftime("%d-%m-%Y")
            hora_str = data_users[1].strftime("%H:%M:%S")
        except:
            usuario = '--'
            fecha_str = '--'
            hora_str = '--'

        return usuario, fecha_str, hora_str
