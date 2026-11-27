import requests
import json

from .path_api_servidor import path_api_servidor
from generales.funcionesGenerales import sin_tildes_unidecode


class ServicioRucDni:
    def __init__(self, parent=None):
        self.parent = parent
        self._ruta_path = f"{path_api_servidor()}/api/consulta_ruc/"

    def obtener_token(self):
        url = f"{self._ruta_path}"

        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            return data.get('datos')
    
    def tipo_de_consumo_api(self):
        ruta_archivo = '//SERVER-DELL/File Pdf/TOKENS/parametros_apis.json'
        # ruta_archivo = 'C:/Users/yorrs/OneDrive/Escritorio/api_sisgep/parametros_apis.json'
        
        with open(ruta_archivo, 'r', encoding='utf-8') as archivo:
            datos =  json.load(archivo)
            return datos

    # usando apis net ....................
    def get_ruc_dni(self, valores):
        token, search, tipo = valores
        params = {
            'token' : token,
            'search' : search,
            'tipo' : tipo
        }
 
        url = f"{self._ruta_path}/busqueda/"
        response = requests.get(url, params=params)

        if response.status_code == 200:
            data = response.json()
            return self.procesa_informacion(data, tipo)
        else:
            return False

    def procesa_informacion(self, datos, tipo):
        if tipo == '0':
            razon_social = datos.get('razonSocial')
            direccion_local = sin_tildes_unidecode(str(datos.get('direccion')))
            direccion = direccion_local + " - " + datos.get('departamento') + " - " + datos.get('provincia') + " - " + datos.get('distrito')    
            apellidoPaterno = ''
            apellidoMaterno = ''
            nombres = ''
        else:
            apellidoPaterno = datos.get('apellidoPaterno')
            apellidoMaterno = datos.get('apellidoMaterno')
            nombres = datos.get('nombres')
            razon_social = apellidoPaterno + ' ' + apellidoMaterno + ' ' + nombres
            direccion = '--'

        return {
            'razonsocial': razon_social,
            'direccion':direccion,
            'apellido_paterno': apellidoPaterno,
            'apellido_materno': apellidoMaterno,
            'nombres': nombres,
        }


    # Usando api sunat - con token ya obtenido ..........
    def get_ruc_dni_sunat(self, valores):
        params = {
            'search' : valores[1],
            'tipo' : valores[2]
        }
     
        url = f"{self._ruta_path}/busqueda/sunat/"

        response = requests.get(url, params=params)
        if response.status_code == 200:
            data = response.json()
            return data
        else:
            return False

    # Usando api sunat - con token ya obtenido ..........
    def get_ruc_dni_keyfacil(self, valores):
        params = {
            'search' : valores[1],
            'tipo' : valores[2]
        }
        url = f"{self._ruta_path}/busqueda/key_facil/"

        response = requests.get(url, params=params)
        if response.status_code == 200:
            data = response.json()
            return data
        else:
            return False


