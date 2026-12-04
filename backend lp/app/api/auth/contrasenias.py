from secrets import token_urlsafe

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from argon2.low_level import Type
from werkzeug.security import check_password_hash


_hasher = PasswordHasher(time_cost=2, memory_cost=19_456, parallelism=1, type=Type.ID)
_hash_simulado = _hasher.hash(token_urlsafe(32))


def hash_contrasenia(contrasenia: str) -> str:
    return _hasher.hash(contrasenia)


def es_hash_argon2id(valor: str | None) -> bool:
    return isinstance(valor, str) and valor.startswith("$argon2id$")


def verificar_contrasenia(contrasenia: str, hash_guardado: str | None) -> bool:
    if isinstance(hash_guardado, str):
        metodo = hash_guardado.partition("$")[0].partition(":")[0]
        if metodo in {"scrypt", "pbkdf2"}:
            try:
                return check_password_hash(hash_guardado, contrasenia)
            except ValueError:
                return False

    tiene_hash = es_hash_argon2id(hash_guardado)
    hash_a_verificar = hash_guardado if tiene_hash and hash_guardado is not None else _hash_simulado

    try:
        coincide = _hasher.verify(hash_a_verificar, contrasenia)
    except (InvalidHashError, VerificationError):
        return False

    return tiene_hash and coincide
