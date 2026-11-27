
import os
import requests

from Modulos.Herramientas.carga_files.factory_file import factoryFile
from ..config import PATH_RED_LOCAL, PATH_RUTA_INTERNA_DOWLOAND, PATH_BASE_SERVIDOR
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
    

class ApiDescargaFilePdf:
    """Para descargar cualquier podf guardado en el servidor segun el modulo y sub ruta pasada """

    def __init__(self, ruta_relativa_cliente:str, parent) :
        self.base_url = f"{PATH_RED_LOCAL}/storage" 
        self.ruta_relativa = ruta_relativa_cliente

        self.ruta_base_servidor = PATH_BASE_SERVIDOR
        self.ruta_dowloand = rtv(PATH_RUTA_INTERNA_DOWLOAND)
        self.nombre_file = ''

        self.modo = 'local'

        self.param_file = factoryFile('','', parent)

    def procesar_pdf_guardado(self):
        if self.modo == 'local':
            self.procesar_busqueda_ruta()
        else:
            response = self.descargar_guia_guardada()

        return {"success": True, "message": 'Documento descargado correctamente',}

    def procesar_busqueda_ruta(self):
        url = f"{self.base_url}/pdf-localizar/{self.ruta_relativa}"
        response = requests.get(url=url)

        status_code = response.status_code
        if status_code == 200:
            datos_api = response.json()
            self.nombre_file = datos_api.get('data').get('filename')
            return datos_api

        elif status_code == 404:
            error_data = response.json()
            mensaje_backend = error_data.get("detail", "Archivo no encontrado en el servidor.")                 
            raise ValueError(mensaje_backend)   

        else:
            raise ValueError(f"Error inesperado del servidor. Código: {status_code}")
            

    def descargar_guia_guardada(self):
        url = f"{self.base_url}/pdf/{self.ruta_relativa}"

        # with requests.get(url=url, stream=True) as response:
        response = requests.get(url=url)
        
        status_code = response.status_code
        if status_code == 200:
            # data = response.json()

            self.guardado_response_data(response)
            # return ruta_guardado

        elif status_code == 404:
            error_data = response.json()
            mensaje_backend = error_data.get("detail", "Archivo no encontrado en el servidor.")                 
            raise ValueError(mensaje_backend)   
        else:
            raise ValueError(f"Error inesperado del servidor. Código: {status_code}")

    def guardado_response_data(self, response):
        ruta_guardado = os.path.join(self.ruta_dowloand, self.nombre_file)
        
        with open(ruta_guardado, 'wb') as f:
            # for chunk in response.iter_content(chunk_size=65536):
            f.write(response.content)

    def guardado_response_base_64(self, response):
        ruta_guardado = os.path.join(self.ruta_dowloand, self.nombre_file)
        
        with open(ruta_guardado, 'wb') as f:
            for chunk in response.iter_content(chunk_size=65536):
                f.write(chunk)

    def mostrar_archivo_generado(self, datos=None):
        if self.modo == 'local':
            ruta_exacta_red = os.path.join(self.ruta_base_servidor, os.path.dirname(self.ruta_relativa))
            self.abrir_ventana_flotante(ruta_exacta_red, self.nombre_file)
        else:
            self.abrir_ventana_flotante(self.ruta_dowloand, self.nombre_file)

    def abrir_ventana_flotante(self, ruta_path_file, nombre_file):
        self.param_file.reasignar_rutas([ruta_path_file, nombre_file])
        self.param_file.zoom_guias()
        self.param_file.mostrar_file_pdf_flotante('Documento PDF')

            
    # def mostrar_archivo_generado_base64(self, datos=None):
    #     # pdf_decode = base64.b64decode(self.base64_str)

    #     ruta_path = rtv(PATH_RUTA_INTERNA_DOWLOAND)
    #     nombre_file = f"{Path(self.ruta_relativa).name}.pdf"
    #     file_path = os.path.join(self.ruta_dowloand, nombre_file)

    #     # # -- Guardamos en la ruta dowloands del programa para descarga lateral ...
    #     with open(file_path, 'wb') as f:
    #         f.write(self.base64_str)

    #     self.param_file.reasignar_rutas([ruta_path, nombre_file])
    #     self.param_file.zoom_guias()
    #     self.param_file.mostrar_file_pdf_flotante('Documento PDF')  
            





