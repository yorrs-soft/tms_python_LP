from pydantic import BaseModel, Field, SecretStr


class Credenciales(BaseModel):
    usuario: str = Field(min_length=1, max_length=128)
    contrasena: SecretStr = Field(min_length=1, max_length=256)


class UsuarioPublico(BaseModel):
    id_usuario: int
    username: str
    rol: str


class Sesion(BaseModel):
    access_token: str
    token_type: str = "bearer"
    usuario: UsuarioPublico
