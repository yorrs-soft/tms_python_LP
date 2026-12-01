class UnidadesError(Exception):
    pass


class PlacaNoExiste(UnidadesError):
    pass


class PlacaDuplicada(UnidadesError):
    pass


class PlacaEnProgramacion(UnidadesError):
    pass
