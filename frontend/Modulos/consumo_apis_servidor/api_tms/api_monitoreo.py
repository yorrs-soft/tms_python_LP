import json

import requests

from Modulos.consumo_apis_servidor.config import PATH_API_TMS


class ApiMonitoreo:

    BASE_URL = f"{PATH_API_TMS}/api/monitoreo" 

    @staticmethod
    def _ejecutar_peticion(metodo, endpoint="", json_data=None, params=None):
        """Método centralizado para ejecutar peticiones HTTP y manejar errores."""
        url = f"{ApiMonitoreo.BASE_URL}{endpoint}"
        
        try:
            response = requests.request(method=metodo, url=url, json=json_data, params=params)
            response.raise_for_status() 

            # Manejo especial para DELETE exitoso (204 No Content)
            if response.status_code == 204:
                return True 

            return response.json()

        except requests.exceptions.HTTPError:
            # Si el backend envía un mensaje de error en el body (como nuestras validaciones de Guava)
            mensaje_backend = response.text if response.text else f"Error HTTP: {response.status_code}" #type:ignore
            raise Exception(mensaje_backend) 

        except requests.exceptions.ConnectionError:
            raise Exception("Error de conexión: ¿Está encendido el servidor Spring Boot?")


    # @staticmethod
    # def crear_cliente(datos_json):
    #      return ApiClientes._ejecutar_peticion("POST", json_data=datos_json)

    # @staticmethod
    # def editar_cliente(datos_json):
    #     return ApiClientes._ejecutar_peticion("PUT", endpoint=f"/{datos_json['ruc']}", json_data=datos_json)

    # @staticmethod
    # def get_informacion_por_ruc(ruc):
    #     return ApiClientes._ejecutar_peticion("GET", endpoint=f"/{ruc}")

    @staticmethod
    def listar_total_viajes(datos_json):
        return ApiMonitoreo._ejecutar_peticion("POST", endpoint="/listar", json_data=datos_json)

    @staticmethod
    def cambiar_estado_viaje(codigo_viaje, estado):
        return ApiMonitoreo._ejecutar_peticion("PATCH", endpoint=f"/{codigo_viaje}/estado", params={"nuevoEstado": estado})


    @staticmethod
    def eliminar_cliente(ruc):
        return ApiMonitoreo._ejecutar_peticion("DELETE", endpoint=f"/{ruc}")


