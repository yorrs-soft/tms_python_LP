class ClientesError(Exception):
    pass


class RucNoExiste(ClientesError):
    pass


class RucDuplicado(ClientesError):
    pass


class RucConProgramacion(ClientesError):
    pass
