import requests

from Modulos.consumo_apis_servidor.config import PATH_API_TMS


class ApiProgramacion:

    BASE_URL = f"{PATH_API_TMS}/api/operaciones" 

    @staticmethod
    def _ejecutar_peticion(metodo, endpoint="", json_data=None):
        url = f"{ApiProgramacion.BASE_URL}{endpoint}"
        
        try:
            response = requests.request(method=metodo, url=url, json=json_data)
            response.raise_for_status() 

            # Manejo especial para DELETE exitoso (204 No Content)
            if response.status_code == 204:
                return True 

            return response.json()

        except requests.exceptions.HTTPError:
            mensaje_backend = response.json()['detail'] if response.text else f"Error HTTP: {response.status_code}" #type:ignore
            raise Exception(mensaje_backend) 

        except requests.exceptions.ConnectionError:
            raise Exception("Error de conexión: ¿ Está encendido el servidor Fast Api ?")


    @staticmethod
    def listar_flota_programaciones():
         return ApiProgramacion._ejecutar_peticion("GET", endpoint='/programacion')


    @staticmethod
    def listar_monitoreo():
         return ApiProgramacion._ejecutar_peticion("GET", endpoint='/monitoreo')


    @staticmethod
    def crear_nueva_programacion(datos_json):
        return ApiProgramacion._ejecutar_peticion("POST", endpoint='/programacion', json_data=datos_json)

    @staticmethod
    def importar_programaciones(datos_json):
        return ApiProgramacion._ejecutar_peticion(
            "POST", endpoint="/programacion/importar", json_data=datos_json
        )


    @staticmethod
    def get_informacion_por_viaje(id_viaje):
        return ApiProgramacion._ejecutar_peticion("GET", endpoint=f'/programacion/{id_viaje}')


    @staticmethod
    def editar_programacion(datos_json, id_viaje):
        return ApiProgramacion._ejecutar_peticion(
            "PUT", endpoint=f'/programacion/{id_viaje}', json_data=datos_json
        )


    @staticmethod
    def eliminar_viaje_programado(id_viaje):
        return ApiProgramacion._ejecutar_peticion("DELETE", endpoint=f'/programacion/{id_viaje}')


    @staticmethod
    def cargar_estados():
        return ApiProgramacion._ejecutar_peticion("GET", endpoint='/estados')

    @staticmethod
    def guardar_cambio_estado(datos_json):
        return ApiProgramacion._ejecutar_peticion("PUT", endpoint='/estados', json_data=datos_json)


    @staticmethod
    def listar_guias_de_Viaje(codigo_viaje):
        return ApiProgramacion._ejecutar_peticion("GET", endpoint=f'/programacion/{codigo_viaje}/guias')


    @staticmethod
    def asociar_guias_a_viaje(data_json, codigo_viaje):
        return ApiProgramacion._ejecutar_peticion("POST", endpoint=f'/programacion/{codigo_viaje}/guias', json_data=data_json)

    
    @staticmethod
    def agregar_incidencia(datos_json):
        return ApiProgramacion._ejecutar_peticion("POST", endpoint='/incidencias', json_data=datos_json)
