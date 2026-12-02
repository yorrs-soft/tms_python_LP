# from Modulos.consumo_apis_servidor.api_tms._http_finanzas import ejecutar_peticion_finanzas
from Modulos.consumo_apis_servidor.config import PATH_API_TMS
import requests


class ApiFactura:
    BASE_URL = f"{PATH_API_TMS}/api/finanzas" 

    @staticmethod
    def _ejecutar_peticion(metodo, endpoint="", json_data=None, params=None):
        url = f"{ApiFactura.BASE_URL}{endpoint}"
        
        try:
            response = requests.request(method=metodo, url=url, json=json_data, params=params)
            response.raise_for_status() 

            # Manejo especial para DELETE exitoso (204 No Content)
            if response.status_code == 204:
                return True 

            return response.json()

        except requests.exceptions.HTTPError:
            # Si el backend envía un mensaje de error en el body (como nuestras validaciones de Guava)
            mensaje_backend = response.json()['detail'] if response.text else f"Error HTTP: {response.status_code}" #type:ignore
            raise Exception(mensaje_backend) 
            
        except requests.exceptions.ConnectionError:
            raise Exception("Error de conexión: ¿Está encendido el servidor Spring Boot?")

    @staticmethod
    def listar_facturas(ruc=None, limite=25, offset=0):
        params = {"limite": limite, "offset": offset}
        if ruc:
            params["ruc"] = ruc

        return ApiFactura._ejecutar_peticion(metodo="GET", endpoint="/facturas", params=params)

    @staticmethod
    def obtener_viajes_pendientes(params):
        return ApiFactura._ejecutar_peticion(metodo="GET", endpoint="/viajes-pendientes", params=params)
    

    @staticmethod
    def obtener_factura(params):
        return ApiFactura._ejecutar_peticion(metodo="GET", endpoint="/facturas", params=params)

    @staticmethod
    def registrar_factura(data_json):
        return ApiFactura._ejecutar_peticion(metodo="POST", endpoint="/facturas", json_data=data_json)
