from typing import Optional

from Modulos.consumo_apis_servidor.api_sisgep.api_upload_archivos import ApiUploadArchivos
from Modulos.consumo_apis_servidor.api_sisgep.gestor_archivos_local import GestorArchivosLocal

from ..config import PATH_BASE_SERVIDOR, PATH_TIPO_CONEXION

class GestorArchivosUniversal:
    def __init__(self,  sub_ruta_red_local: str = "", payload_api: Optional[dict] = None):
        """
        modo: 'local' (guarda directo en Windows) o 'api' (envía a FastAPI)
        ruta_red_local: ej. r"\\SERVER-DELL\\File Pdf\\OPERACIONES"
        """
        self.modo = PATH_TIPO_CONEXION
        self.ruta_red_local = PATH_BASE_SERVIDOR
        self.payload_api = payload_api

    def ejecutar_guardado(self, ruta_destino: str, rutas_locales_archivos: list) -> str:
        if self.modo == "local":

            # 1. Motor Frontend: Guarda usando la red de Windows nativa
            gestor_local = GestorArchivosLocal(self.ruta_red_local)
            resultado = gestor_local.procesar_y_guardar_directo(ruta_destino, rutas_locales_archivos)
            return f"Archivos procesados y guardados con éxito"
            
        elif self.modo == "api":

            # 2. Motor Backend: Envía los archivos al servidor FastAPI
            gestor_api = ApiUploadArchivos(rutas_locales_archivos, ruta_destino, self.payload_api)
            respuesta = gestor_api.subir_y_fusionar()
            return respuesta
            
        else:
            raise ValueError("Modo de conexión no válido. Use 'local' o 'api'.")
