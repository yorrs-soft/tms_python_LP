
class ClientesError(Exception):
	pass

class RucNoExiste(ClientesError):
	pass

class RucConProgramacion(ClientesError):
	pass