import requests

from Modulos.consumo_apis_servidor.config import PATH_API_TMS


def _mensaje_validacion(detalle):
    mensajes = []
    for error in detalle:
        if isinstance(error, dict) and error.get("msg"):
            ubicacion = error.get("loc") or ()
            campo = ".".join(str(parte) for parte in ubicacion[1:])
            mensajes.append(f"{campo}: {error['msg']}" if campo else error["msg"])
    return "\n".join(mensajes)


def ejecutar_peticion_finanzas(metodo, endpoint, json_data=None, params=None):
    url = f"{PATH_API_TMS.rstrip('/')}/api/finanzas{endpoint}"

    try:
        respuesta = requests.request(
            method=metodo, url=url, json=json_data, params=params, timeout=15
        )
        respuesta.raise_for_status()
    except requests.exceptions.Timeout as exc:
        raise RuntimeError("La API del TMS tardó demasiado en responder.") from exc
    except requests.exceptions.ConnectionError as exc:
        raise RuntimeError("No se pudo conectar con la API del TMS.") from exc
    except requests.exceptions.HTTPError as exc:
        mensaje = f"Error HTTP {respuesta.status_code}."
        try:
            contenido = respuesta.json()
        except ValueError:
            contenido = None

        if isinstance(contenido, dict):
            detalle = contenido.get("detail")
            if isinstance(detalle, str) and detalle:
                mensaje = detalle
            elif isinstance(detalle, list):
                mensaje = _mensaje_validacion(detalle) or mensaje

        raise RuntimeError(mensaje) from exc

    try:
        return respuesta.json()
    except ValueError as exc:
        raise RuntimeError("La API del TMS devolvió una respuesta inválida.") from exc
