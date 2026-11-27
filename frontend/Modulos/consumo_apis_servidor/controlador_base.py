
from PyQt5.QtWidgets import QMessageBox
from Modulos.Herramientas.barra_estado import SingletonMainWindow
from Modulos.consumo_apis_servidor.api_task_general import ApiManager


class ControladorBase:
    """Clase Padre que inyecta la fachada de API a todos los módulos"""

    # def __init__(self, parent):
    #     self.parent = parent
    #     self.main_principal = SingletonMainWindow.get_instance()

    def setup_controlador(self):
        self.main_principal = SingletonMainWindow.get_instance()

    def ejecutar_api_con_modal(self, 
                            funcion_api, 
                            callback_exito=None, 
                            callback_error=None,
                            mostrar_alerta_exito=True, 
                            mostrar_alerta_error=True,
                            *args, **kwargs):

        self.mostrar_spinner_modal() #type:ignore
        manager:ApiManager = self.main_principal.api_manager #type:ignore
        
        def _procesar_exito(mensaje_backend, datos):
            if mostrar_alerta_exito:
                # 1. Si es un diccionario (viene de una API directa)
                if isinstance(datos, dict):
                    msg_real = datos.get('message', 'Proceso completado')
                    
                # 2. Si es un texto puro (viene de tu Gestor Universal)
                elif isinstance(datos, str):
                    msg_real = datos
                    
                # 3. Caso por defecto ("OK")
                else:
                    msg_real = mensaje_backend

                # msg_real = datos.get('message', 'Proceso completado con éxito') if isinstance(datos, dict) else mensaje_backend
                QMessageBox.information(self, "Informe", msg_real)

            # -- si se pasa una funcion personalziada..
            if callback_exito:
                callback_exito(datos)

        def _procesar_error(mensaje_error):
            # 1. Si el flag está activo, mostramos la ventana clásica
            if mostrar_alerta_error:
                QMessageBox.warning(self, "Advertencia", mensaje_error)
            
            # 2. Si el programador pasó una función personalizada, la ejecutamos
            # (ej. pintar el borde del input de rojo, o limpiar un combo)
            if callback_error:
                callback_error(mensaje_error)

        manager.ejecutar_tarea(
            func=funcion_api,
            callback_exito=_procesar_exito,
            callback_error=_procesar_error,
            callback_termino=self._restaurar_ui_modal,
            usar_spinner_global=False,
            *args, **kwargs
        )


    # --- LOS CALLBACKS VISUALES ---
    def mi_funcion_error(self, mensaje):
        QMessageBox.warning(self, "Advertencia", mensaje)

    def _restaurar_ui_modal(self):
        self.ocultar_spinner_modal() #type:ignore

