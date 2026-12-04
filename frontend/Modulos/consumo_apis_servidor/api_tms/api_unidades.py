import requests

from Modulos.consumo_apis_servidor.config import PATH_API_TMS

class ApiUnidades:
    BASE_URL = f"{PATH_API_TMS}/api/unidades" 


    @staticmethod
    def _ejecutar_peticion(metodo, endpoint="", json_data=None, params=None):
        url = f"{ApiUnidades.BASE_URL}{endpoint}"
        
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
            raise Exception("Error de conexión: ¿ Está encendido el servidor FastAPI ?")


    @staticmethod
    def listar_unidades():
         return ApiUnidades._ejecutar_peticion("GET")

    @staticmethod
    def crear_unidad(datos_json):
        return ApiUnidades._ejecutar_peticion("POST", endpoint=f"/", json_data=datos_json)


    # @staticmethod
    # def get_informacion_por_ruc(ruc):
    #     return ApiUnidades._ejecutar_peticion("GET", endpoint=f"/{ruc}")

    # @staticmethod
    # def listar_clientes():
    #     return ApiUnidades._ejecutar_peticion("GET", endpoint="")

    # @staticmethod
    # def listar_clientes_filtro(filtro):
    #     return ApiUnidades._ejecutar_peticion("GET", endpoint="/buscar", params={"filtro": filtro})

    # @staticmethod
    # def eliminar_cliente(ruc):
    #     return ApiUnidades._ejecutar_peticion("DELETE", endpoint=f"/{ruc}")


