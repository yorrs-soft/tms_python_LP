from Modulos.consumo_apis_servidor.api_tms._http_finanzas import ejecutar_peticion_finanzas


class ApiFinanzas:
    @staticmethod
    def registrar_abono(id_factura, datos_json):
        return ejecutar_peticion_finanzas(
            "POST", f"/facturas/{id_factura}/abonos", json_data=datos_json
        )
