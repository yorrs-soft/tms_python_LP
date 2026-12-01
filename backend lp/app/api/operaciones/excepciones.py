class OperacionesError(Exception):
    pass


class PlacaNoExiste(OperacionesError):
    pass


class ConductorNoExiste(OperacionesError):
    pass


class UsuarioNoExiste(OperacionesError):
    pass


class IdNoExiste(OperacionesError):
    pass


class ViajeConEstado(OperacionesError):
    pass


class ViajeFacturado(OperacionesError):
    pass


class EstadoNoExiste(OperacionesError):
    pass


class EstadoDesactualizado(OperacionesError):
    pass
