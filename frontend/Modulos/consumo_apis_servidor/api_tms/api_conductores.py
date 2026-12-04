import requests
from urllib.parse import quote

from Modulos.consumo_apis_servidor.config import PATH_API_TMS


class ApiConductores:
    BASE_URL = f"{PATH_API_TMS}/api/conductores"

    @staticmethod
    def _ejecutar_peticion(metodo, endpoint="", json_data=None, params=None):
        try:
            response = requests.request(
                method=metodo, url=f"{ApiConductores.BASE_URL}{endpoint}",
                json=json_data, params=params, timeout=15
            )
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.HTTPError as exc:
            try:
                mensaje = response.json().get("detail", str(exc))
            except ValueError:
                mensaje = str(exc)
            if isinstance(mensaje, list):
                mensaje = "\n".join(
                    f"{error['loc'][-1]}: {error['msg']}" for error in mensaje
                )
            raise Exception(str(mensaje)) from exc
        except requests.exceptions.ConnectionError as exc:
            raise Exception("Error de conexión: ¿ Está encendido el servidor FastAPI ?") from exc
        except requests.exceptions.Timeout as exc:
            raise Exception("El servidor tardó demasiado en responder. Actualice el listado antes de reintentar.") from exc

    @staticmethod
    def listar_conductores():
        return ApiConductores._ejecutar_peticion("GET", endpoint="/")

    @staticmethod
    def listar_conductores_filtro(filtro):
        return ApiConductores._ejecutar_peticion("GET", endpoint="/buscar", params={"filtro": filtro})

    @staticmethod
    def get_informacion_por_dni(dni):
        return ApiConductores._ejecutar_peticion("GET", endpoint=f"/{quote(dni, safe='')}")

    @staticmethod
    def crear_conductor(datos_json):
        return ApiConductores._ejecutar_peticion("POST", endpoint="/", json_data=datos_json)

    @staticmethod
    def editar_conductor(dni, datos_json):
        return ApiConductores._ejecutar_peticion("PUT", endpoint=f"/{quote(dni, safe='')}", json_data=datos_json)

    @staticmethod
    def eliminar_conductor(dni):
        return ApiConductores._ejecutar_peticion("DELETE", endpoint=f"/{quote(dni, safe='')}")
