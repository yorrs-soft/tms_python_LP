from accesdatabase.sql_statement import DatabaseManager, DatabaseFacade

class AuditoriaDAO():
    def __init__(self):
        super().__init__()
        db_manager = DatabaseManager()
        self.consultas_exe = DatabaseFacade(db_manager)

    def cerrar_conexion(self):
        self.consultas_exe.close_connection()

    def fin_conexion(self):
        self.consultas_exe.update_conex()

    def guardar_auditoria(self, param):
        query = """
            INSERT INTO auditoria
            (usuario, modulo, accion, tabla, registro_id, descripcion)
            values(%s,%s,%s,%s,%s,%s)
        """
        if self.consultas_exe.execute_commit_single(query, param):
            return True