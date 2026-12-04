from fastapi import Depends

from app.core.db import BaseRepository, obtener_conexion_bd


class UsuarioRepository(BaseRepository):
    def __init__(self, db_connection=Depends(obtener_conexion_bd)):
        super().__init__(db_connection)

    def buscar_por_usuario(self, usuario: str):
        print(usuario)
        return self.execute_query(
            """
            SELECT id_usuario, username, contrasena, rol
            FROM usuarios
            WHERE username = %s
            LIMIT 1
            """,
            (usuario,),
            fetch_one=True,
        )

    def buscar_por_id(self, id_usuario: int):
        return self.execute_query(
            """
            SELECT id_usuario, username, rol
            FROM usuarios
            WHERE id_usuario = %s
            """,
            (id_usuario,),
            fetch_one=True,
        )
