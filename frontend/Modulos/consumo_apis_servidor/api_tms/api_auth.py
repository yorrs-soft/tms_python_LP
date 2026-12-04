import requests

from Modulos.consumo_apis_servidor.config import PATH_API_TMS


def iniciar_sesion(usuario: str, contrasena: str) -> dict:
    if not PATH_API_TMS:
        raise RuntimeError("Configura PATH_API_TMS en el .env del frontend.")

    try:
        respuesta = requests.post(
            f"{PATH_API_TMS.rstrip('/')}/api/auth/login",
            json={"usuario": usuario, "contrasena": contrasena},
            timeout=10,
            allow_redirects=False,
        )
    except requests.exceptions.RequestException as exc:
        raise RuntimeError("No se pudo conectar al servidor TMS.") from exc

    if respuesta.status_code == 401:
        raise RuntimeError("Usuario o contraseña incorrectos.")
    if respuesta.status_code != 200:
        raise RuntimeError(f"No se pudo iniciar sesión (HTTP {respuesta.status_code}).")

    try:
        datos = respuesta.json()
        if datos["access_token"] and datos["usuario"]["username"]:
            return datos
    except (ValueError, KeyError, TypeError):
        pass
    raise RuntimeError("La respuesta del servidor no contiene la sesión.")
