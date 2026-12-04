class ConductoresError(Exception):
    pass


class DniNoExiste(ConductoresError):
    pass


class DniDuplicado(ConductoresError):
    pass


class DniConProgramacion(ConductoresError):
    pass
