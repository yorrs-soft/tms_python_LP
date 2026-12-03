# excepciones.py

class OperacionesError(Exception):
	pass

class PlacaNoExiste(OperacionesError):
	pass


class ConductorNoExiste(OperacionesError):
	pass

class IdNoExiste(OperacionesError):
	pass

class ViajeConEstado(OperacionesError):
	pass

class ViajeFacturado(OperacionesError):
	pass

class SoatVencido(OperacionesError):
	pass


class RevisionTecnicaVencida(OperacionesError):
	pass


class ConflictoEstadoProgramacion(Exception):
    pass



class GuiasNoCargadas(OperacionesError):
	pass