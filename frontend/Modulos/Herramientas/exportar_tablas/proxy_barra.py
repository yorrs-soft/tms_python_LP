
class ProxyBarra:
    """
    Interceptor que convierte el 0-100% del reporte de Excel
    en un rango relativo (ej: 50-100%) para la barra principal.
    """
    def __init__(self, senal_original, inicio=50):
        self.senal = senal_original
        self.inicio = inicio
        self.rango = 100 - inicio # El espacio que nos queda (ej: 50%)

    def emit(self, porcentaje_excel):
        # Matemáticas: Si Excel dice 50%, y mi rango es 50-100:
        # Resultado = 50 + (50 * 0.5) = 75%
        valor_real = self.inicio + int(porcentaje_excel * (self.rango / 100))
        self.senal.emit(valor_real)
