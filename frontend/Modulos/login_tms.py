from urllib.parse import urlsplit

from PyQt5 import uic
from PyQt5.QtCore import QThread, Qt
from PyQt5.QtGui import QIcon, QKeyEvent
from PyQt5.QtWidgets import QApplication, QDialog, QMessageBox

from Modulos.Herramientas.ruta_relativa import resolver_ruta
from Modulos.consumo_apis_servidor.api_tms.api_auth import iniciar_sesion
from Modulos.consumo_apis_servidor.api_tms.sesion_tms import guardar_sesion
from Modulos.consumo_apis_servidor.config import PATH_API_TMS
from generales.funcionesGenerales import conectar_mayusculas, manejar_tecla_enter


class TareaLogin(QThread):
    def __init__(self, usuario: str, contrasena: str, parent):
        super().__init__(parent)
        self.usuario = usuario
        self.contrasena = contrasena
        self.resultado = None
        self.error = None

    def run(self):
        try:
            self.resultado = iniciar_sesion(self.usuario, self.contrasena)
        except RuntimeError as exc:
            self.error = str(exc)
        finally:
            self.contrasena = ""


class LoginTMS(QDialog):
    def __init__(self):
        super().__init__()
        uic.loadUi(resolver_ruta("UI/loginUsuario.ui"), self)

        self.setWindowTitle("Inicio de sesión")
        self.setWindowIcon(QIcon(":/icons/usulogin")) 
        
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)

        self.tarea = None
        self.perfil = None

        self.listaw = [self.usuario, self.contrasena, self.combo_conexion, self.btiniciar]
        
        host = urlsplit(PATH_API_TMS or "").hostname
        self.tipo_conexion = (
            "CONEXION_LOCAL" if host in {"localhost", "127.0.0.1", "::1"}
            else "CONEXION_INTERNET"
        )
        
        self.eventos()

    def eventos(self):
        self.btiniciar.clicked.connect(self.ingresar)
        self.usuario.setFocus()

        conectar_mayusculas(self.usuario)
        self.contrasena.setStyleSheet("background-image : url(':/icons/editclave'); background-repeat:no-repeat; background-position:right")
        self.usuario.setStyleSheet("background-image : url(':/icons/validausuario'); background-repeat:no-repeat; background-position:right")
        

    def keyPressEvent(self, a0:QKeyEvent):
        wfocus = QApplication.focusWidget()
        event= a0
        if event.key()==Qt.Key_Return or event.key()==Qt.Key_Enter :
            manejar_tecla_enter(self, self.listaw, wfocus)

        else:
            super().keyPressEvent(event)
    

    def ingresar(self):
        if self.tarea is not None:
            return
        usuario = self.usuario.text().strip()
        contrasena = self.contrasena.text()
        if not usuario or not contrasena:
            QMessageBox.warning(self, "Inicio de sesión", "Ingresa tu usuario y contraseña.")
            return

        # self.contrasena.clear()
        self.btiniciar.setEnabled(False)
        self.tarea = TareaLogin(usuario, contrasena, self)
        self.tarea.finished.connect(self.procesar_login)
        self.tarea.start()

    def procesar_login(self):
        tarea = self.tarea
        self.tarea = None
        self.btiniciar.setEnabled(True)
        if tarea.resultado is None:  #type:ignore
            QMessageBox.warning(
                self, "Inicio de sesión", tarea.error or "No se pudo iniciar sesión."  #type:ignore
            )
            self.contrasena.setFocus()
        else:
            guardar_sesion(tarea.resultado["access_token"])  #type:ignore
            self.perfil = tarea.resultado["usuario"]  #type:ignore
            self.accept()
        tarea.deleteLater()  #type:ignore

    def reject(self):
        if self.tarea is None:
            super().reject()
