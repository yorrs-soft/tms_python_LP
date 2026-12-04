from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.core.config import TMS_JWT_SECRET

ALGORITMO = "HS256"
EMISOR = "sisgep-tms"
VIGENCIA = timedelta(hours=6)
bearer = HTTPBearer(auto_error=False)


def clave_firma() -> str:
    clave = TMS_JWT_SECRET
    print(TMS_JWT_SECRET)
    if len(clave.encode()) < 32:
        raise RuntimeError("Configura TMS_JWT_SECRET con una clave aleatoria de 32 bytes o más.")
    return clave


def crear_token_acceso(id_usuario: int) -> str:
    ahora = datetime.now(timezone.utc)
    return jwt.encode(
        {"sub": str(id_usuario), "iss": EMISOR, "iat": ahora, "exp": ahora + VIGENCIA},
        clave_firma(),
        algorithm=ALGORITMO,
    )


def sesion_invalida() -> HTTPException:
    return HTTPException(
        status_code=401,
        detail="Sesión inválida o vencida. Inicia sesión nuevamente.",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user_id(
    credenciales: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> int:
    if credenciales is None:
        raise sesion_invalida()
    try:
        datos = jwt.decode(
            credenciales.credentials,
            clave_firma(),
            algorithms=[ALGORITMO],
            issuer=EMISOR,
            options={"require": ["sub", "iss", "iat", "exp"]},
        )
        id_usuario = int(datos["sub"])
    except (jwt.InvalidTokenError, ValueError, TypeError) as exc:
        raise sesion_invalida() from exc
    if id_usuario <= 0:
        raise sesion_invalida()
    return id_usuario


UsuarioActual = Annotated[int, Depends(get_current_user_id)]
