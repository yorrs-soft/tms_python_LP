class FinanzasError(Exception):
    pass


class FacturaNoExiste(FinanzasError):
    pass


class UsuarioNoExiste(FinanzasError):
    pass


class ViajesNoExisten(FinanzasError):
    pass


class FacturaDuplicada(FinanzasError):
    pass


class ViajesDeOtroCliente(FinanzasError):
    pass


class AbonoSuperaSaldo(FinanzasError):
    pass


class FacturaExiste(FinanzasError):
    pass


class ViajesYaFacturados(FinanzasError):
    pass


class ViajesSinGuias(FinanzasError):
    pass

class MontoFacturaNoCoincide(FinanzasError):
    pass


class BancoNoDisponible(FinanzasError):
    pass


class DatosCobroInvalidos(FinanzasError):
    pass


class FacturaDeOtroCliente(FinanzasError):
    pass
