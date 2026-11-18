# excepciones.py

class OperacionesError(Exception):
	pass

class PlacaNoExiste(OperacionesError):
	pass


class ConductorNoExiste(OperacionesError):
	pass