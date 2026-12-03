from Modulos.consumo_apis_servidor.config import PATH_API_TMS
import requests


class ApiFinanzas:
    BASE_URL = f"{PATH_API_TMS}/api/finanzas" 

    @staticmethod
    def _ejecutar_peticion(metodo, endpoint="", json_data=None, params=None):
        url = f"{ApiFinanzas.BASE_URL}{endpoint}"
        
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
    def listar_finanzas():
        return ApiFinanzas._ejecutar_peticion(metodo="GET")


    @staticmethod
    def listar_facturas_pendientes(ruc):
        return ApiFinanzas._ejecutar_peticion(metodo="GET", endpoint=f"/facturas-pendientes/{ruc}")

    @staticmethod
    def listar_bancos():
        return ApiFinanzas._ejecutar_peticion(metodo="GET", endpoint="/bancos")


    @staticmethod
    def registrar_cobro_facturas(data_json):
        return ApiFinanzas._ejecutar_peticion(metodo="POST", endpoint="/cobros", json_data=data_json)






    # @staticmethod
    # def obtener_viajes_pendientes(params):
    #     return ApiFinanzas._ejecutar_peticion(metodo="GET", endpoint="/viajes-pendientes", params=params)
    

    # @staticmethod
    # def obtener_factura(params):
    #     return ApiFinanzas._ejecutar_peticion(metodo="GET", endpoint="/facturas", params=params)

    # @staticmethod
    # def registrar_factura(data_json):
    #     return ApiFinanzas._ejecutar_peticion(metodo="POST", endpoint="/facturas", json_data=data_json)

    # @staticmethod
    # def registrar_abono(id_factura, datos_json):
    #     return Apiejecutar_peticion_finanzas(
    #         "POST", f"/facturas/{id_factura}/abonos", json_data=datos_json
    #     )
