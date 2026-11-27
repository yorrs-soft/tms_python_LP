
from .config import MYSQL_DATA_BASE, MYSQL_HOST, MYSQL_PASSWORD, MYSQL_USER

import mysql.connector as conx

def obtener_conexion_bd():
    conexion = conx.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DATA_BASE,
        sql_mode="ALLOW_INVALID_DATES",
        auth_plugin="caching_sha2_password",
    )

    try:
        yield conexion

    finally:
        conexion.close()

class BaseRepository:
    def __init__(self, db_connection):
        # Recibe la conexión ya abierta desde obtener_conexion_bd()
        self.db = db_connection

    def execute_query(self, query: str, params: tuple = None, fetch_one: bool = False, as_dict: bool = True): #type:ignore
        cursor = None
        try:
            cursor = self.db.cursor(dictionary=as_dict)
            cursor.execute(query, params)
            resultado = cursor.fetchone() if fetch_one else cursor.fetchall()
            return resultado
        finally:
            if cursor is not None:
                cursor.close()


    def execute_transaction(self, query: str, params: tuple = None, hacer_commit:bool= True, row_count:bool=True): #type:ignore
        cursor = None
        try:
            cursor = self.db.cursor()
            cursor.execute(query, params)
            
            resultado = ( cursor.rowcount if row_count else cursor.lastrowid )

            if hacer_commit:
                self.db.commit()

            return resultado

        except Exception:
            self.db.rollback()
            raise
        finally:
            if cursor is not None:
                cursor.close()


    def execute_many_transaction(self, query: str, params: list, hacer_commit:bool=True):
        cursor = None
        try:
            cursor = self.db.cursor()
            cursor.executemany(query, params)
            if hacer_commit:
                self.db.commit()
            return cursor.rowcount
        except Exception:
            self.db.rollback()
            raise
        finally:
            if cursor is not None:
                cursor.close()


    def confirmar_transaccion(self):
        self.db.commit()













# except conx.errors.ProgrammingError as err:
#     raise HTTPException(status_code=400, detail=f"Error de sintaxis SQL: {err.msg}")
# except Exception as e:
#     raise HTTPException(status_code=500, detail=f"Error inesperado de lectura: {str(e)}")
