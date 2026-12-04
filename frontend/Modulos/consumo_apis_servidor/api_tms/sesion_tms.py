import requests


_token_acceso = None


def guardar_sesion(token: str) -> None:
    global _token_acceso
    _token_acceso = token


def limpiar_sesion() -> None:
    global _token_acceso
    _token_acceso = None


def peticion_tms(*, method, url, timeout=15, **kwargs):
    token = _token_acceso
    if token is None:
        raise RuntimeError("Inicia sesión para usar el TMS.")

    def autenticar(peticion):
        peticion.headers["Authorization"] = f"Bearer {token}"
        return peticion

    respuesta = requests.request(
        method=method, url=url, timeout=timeout, auth=autenticar, **kwargs
    )
    if respuesta.status_code == 401 and _token_acceso == token:
        limpiar_sesion()
    return respuesta
