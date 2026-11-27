from accesdatabase.sql_statement import DatabaseManager, DatabaseFacade


class SentenciasUsuariosWeb ():
	def __init__(self):
		# super().__init__()
		db_manager = DatabaseManager()
		self.consultas_exe = DatabaseFacade(db_manager)

	def cerrar_conexion(self):
		self.consultas_exe.close_connection()

	def fin_conexion(self):
		self.consultas_exe.update_conex()

	def lista_usuarios_web(self):
		query = "SELECT id_usuario, username, password, status FROM usuarios_web limit 6"
		return self.consultas_exe.execute_sql_transaccion(query)

	