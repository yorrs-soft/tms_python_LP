from PyQt5.QtCore import QRunnable, QObject, pyqtSignal, QThreadPool

# -- Clase principal para controlar peticiones en segundo plano ------------
# --------------------------------------------------------------------------

class ApiSignals(QObject):
    """Señales que emitirá la tarea"""
    finished = pyqtSignal(bool, str, object)  

class ApiTaskGeneral(QRunnable):
    """Tarea genérica para ejecutar cualquier función de la API en un hilo"""
    def __init__(self, func, *args, **kwargs):
        super().__init__()
        self.func = func          # Cualquier Función
        self.args = args          # argumentos posicionales
        self.kwargs = kwargs      # argumentos nombrados
        self.signals = ApiSignals()
     
    def run(self):
        try:
            resultado = self.func(*self.args, **self.kwargs)
            if isinstance(resultado, tuple) and len(resultado) == 3:
                exito, mensaje, datos = resultado
            else:
                exito, mensaje, datos = True, "OK", resultado
                
            self.signals.finished.emit(exito, mensaje, datos)

        except ValueError as e:
            self.signals.finished.emit(False, str(e), None)
        
        except Exception as e:
            self.signals.finished.emit(False, str(e), None)


class ApiManager(QObject):
    _instancia = None

    loading_started = pyqtSignal()
    loading_finished = pyqtSignal()

    def ejecutar_tarea(self, func, 
        callback_exito, 
        callback_error=None, 
        callback_termino=None,
        usar_spinner_global=True, 
        *args, **kwargs):

       # -- Emite la señal del spinner---
        if usar_spinner_global:
            self.loading_started.emit()

        tarea = ApiTaskGeneral(func, *args, **kwargs)

        def on_finished(exito, mensaje, datos):
            if usar_spinner_global:
                self.loading_finished.emit()
            
            if callback_termino:
                callback_termino()
            
            if exito:
                callback_exito(mensaje, datos)
            elif callback_error:
                callback_error(mensaje)
                
        tarea.signals.finished.connect(on_finished)
        QThreadPool.globalInstance().start(tarea)



    def _rutina_salvavidas_token(self, func_original, cb_exito, cb_error, cb_termino, usa_spinner, *args, **kwargs):
        """Intenta renovar el token y reintenta la tarea original"""
        # Aquí crearías otra ApiTaskGeneral rápida para ir al endpoint /refresh.
        # Si tiene éxito, llamas a self.ejecutar_tarea(...) pasándole func_original de nuevo.
        # Si falla (ej. el refresh token también expiró tras 7 días), llamas a cb_error para mandarlo al Login.
        pass
