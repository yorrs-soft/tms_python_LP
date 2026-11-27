from typing import Optional

import requests
from pathlib import Path

from Modulos.consumo_apis_servidor.config import PATH_RED_LOCAL

class ApiUploadArchivos:
    def __init__(self, rutas_locales: list, ruta_destino_api:str, payload:Optional[dict]=None):
        self.base_url = f"{PATH_RED_LOCAL}/storage" 
        
        self.rutas_locales = rutas_locales
        self.ruta_destino_api = ruta_destino_api
        self.payload = payload

    def subir_y_fusionar(self):
        url = f"{self.base_url}/pdf/upload-lote/{self.ruta_destino_api}"        
        archivos_abiertos = []
        payload_files = []
        
        try:
            # A. Armamos el Multipart/Form-Data dinámico
            for ruta in self.rutas_locales:
                path_obj = Path(ruta)
                f = open(path_obj, 'rb')
                archivos_abiertos.append(f)
                
                mime_type = "application/pdf" if path_obj.suffix.lower() == ".pdf" else "image/jpeg"
                
                payload_files.append(
                    ('archivos', (path_obj.name, f, mime_type))
                )

            # creamos un diccionario ---
            kwargs = {"files": payload_files}
            if self.payload:
                kwargs["data"] = self.payload #type:ignore

            response = requests.post(url, **kwargs) #type:ignore
            status_code = response.status_code
            # response = requests.post(url, data=self.payload, files=payload_files)

            
            if status_code == 200:
                return response.json() 
                
            # elif status_code == 401:
            #     raise ValueError("Sesión expirada o no autorizada. Vuelva a iniciar sesión.")
                
            else:
                error_data = response.json()
                mensaje_backend = error_data.get("detail", f"Fallo en el servidor. Código: {status_code}")
                raise ValueError(mensaje_backend)

        finally:
            for f in archivos_abiertos:
                f.close()


