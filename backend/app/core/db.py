
from .config import MYSQL_DATA_BASE, MYSQL_HOST, MYSQL_PASSWORD, MYSQL_USER

import mysql.connector as conx

def obtener_conexion_bd():
    conexion = None
    try:
        conexion = conx.connect(
            host=MYSQL_HOST,
            user= MYSQL_USER,
            password= MYSQL_PASSWORD,
            database= MYSQL_DATA_BASE,
            sql_mode = "ALLOW_INVALID_DATES",
            auth_plugin = 'caching_sha2_password'
        )

        if conexion.is_connected():
            yield conexion 

    finally:
        if conexion is not None and conexion.is_connected():
            conexion.close()


class BaseRepository:
    def __init__(self, db_connection):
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
            


    
    def execute_transaction(self, query: str, params: tuple = None, hacer_commit:bool= True): #type:ignore
        """Reemplaza a execute_commit_single / insert_transaccion / update_transaccion"""
        try:
            cursor = self.db.cursor()
            cursor.execute(query, params)
           
            if hacer_commit:
                self.db.commit()
            
            row_id = cursor.lastrowid
            cursor.close()
            return row_id
            
        except conx.errors.IntegrityError as err:
            self.db.rollback()
            # Error 409: Conflicto (ej. clave primaria duplicada)
            raise HTTPException(status_code=409, detail=f"Conflicto de integridad: {err.msg}")
        except conx.errors.ProgrammingError as err:
            self.db.rollback()
            raise HTTPException(status_code=400, detail=f"Error SQL en escritura: {err.msg}")
        except Exception as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=f"Error inesperado de escritura: {str(e)}")


    def execute_many_transaction(self, query: str, params: list, hacer_commit:bool=True):
        """Reemplaza a execute_commit_transaccion (para múltiples registros)"""
        try:
            cursor = self.db.cursor()
            cursor.executemany(query, params)
            
            if hacer_commit:
                self.db.commit()

            row_count = cursor.rowcount
            cursor.close()
            return row_count
            
        except conx.errors.IntegrityError as err:
            self.db.rollback()
            raise HTTPException(status_code=409, detail=f"Conflicto de integridad múltiple: {err.msg}")
        except Exception as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=f"Error inesperado masivo: {str(e)}")


    def confirmar_transaccion(self):
        """Confirma todas las operaciones pendientes en esta conexión"""
        self.db.commit()








# except conx.errors.ProgrammingError as err:
#     raise HTTPException(status_code=400, detail=f"Error de sintaxis SQL: {err.msg}")
# except Exception as e:
#     raise HTTPException(status_code=500, detail=f"Error inesperado de lectura: {str(e)}")
