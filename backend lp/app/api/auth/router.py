from fastapi import APIRouter, Depends, HTTPException, Response

from .contrasenias import verificar_contrasenia
from .schemas import Credenciales, Sesion, UsuarioPublico
from .security import UsuarioActual, crear_token_acceso, sesion_invalida
from .usuario_repository import UsuarioRepository


router = APIRouter(prefix="/api/auth", tags=["autenticación"])


@router.post("/login", response_model=Sesion)
def login(
    datos: Credenciales,
    respuesta: Response,
    repo: UsuarioRepository = Depends(),
):
    fila = repo.buscar_por_usuario(datos.usuario.strip())
    hash_guardado = fila["contrasena"] if fila else None #type:ignore

    if not verificar_contrasenia(datos.contrasena.get_secret_value(), hash_guardado) or not fila: #type:ignore
        raise HTTPException(401, "Usuario o contraseña incorrectos.")

    usuario = UsuarioPublico(**fila) #type:ignore
    respuesta.headers["Cache-Control"] = "no-store"
    return Sesion(access_token=crear_token_acceso(usuario.id_usuario), usuario=usuario)


@router.get("/me", response_model=UsuarioPublico)
def me(id_usuario: UsuarioActual, repo: UsuarioRepository = Depends()):
    fila = repo.buscar_por_id(id_usuario)
    if not fila:
        raise sesion_invalida()
    return UsuarioPublico(**fila) #type:ignore
