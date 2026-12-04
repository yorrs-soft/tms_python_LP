from dotenv import load_dotenv
import os
import sys

from generales.funcionesGenerales import conectar_mayusculas

load_dotenv()

from Modulos.consumo_apis_servidor.api_tms.api_auth import iniciar_sesion
from Modulos.consumo_apis_servidor.api_tms.sesion_tms import guardar_sesion
import requests
from xml.dom import minidom

from PyQt5 import uic #type:ignore
from PyQt5.QtGui import (QIcon, QKeyEvent)
from PyQt5.QtCore import (QThread, Qt)
from PyQt5.QtWidgets import (QApplication, QDialog, QMessageBox  )

from generales.funcionesFormato import estiloQframe
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv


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


qtCreatorFile = rtv("UI/loginUsuario.ui")   
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class ui_login(QDialog, ui_form):
    def __init__(self, parent= None):  
        super().__init__()
        self.setup_controlador()

        self.setupUi(self) 
    
        self.setWindowTitle("Login de Usuarios")
        self.setWindowIcon(QIcon(":/icons/usulogin")) 
        
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)

        estiloQframe(self)
        self.setStyleSheet(self.estiloFrame)

        self.listaw = [self.combotipo, self.usuario, self.contrasena, self.combo_conexion, self.bt_iniciar]
        self.eventos()  

    #=========================  FUNCIONES  =====================================

    def keyPressEvent(self, a0:QKeyEvent):
        wfocus = QApplication.focusWidget()
        event= a0
        if event.key()==Qt.Key_Return or event.key()==Qt.Key_Enter :
            fc.manejar_tecla_enter(self, self.listaw, wfocus)
        
        else:
            super().keyPressEvent(event)
    
    
    def eventos(self):
        self.llenacombo()
        conectar_mayusculas(self.usuario)
        self.bt_iniciar.clicked.connect(self.inicioSesion)

        self.contrasena.setStyleSheet("background-image : url(':/icons/editclave'); background-repeat:no-repeat; background-position:right")
        self.usuario.setStyleSheet("background-image : url(':/icons/validausuario'); background-repeat:no-repeat; background-position:right")
        

    def llenacombo(self):
        # self.combotipo.addItems(["Usuario", "Administrador"])
        # self.combotipo.setCurrentIndex(0)

        self.combo_conexion.addItems(["Local", "Internet"])
        self.combo_conexion.setCurrentIndex(0)


    def inicioSesion(self):
        usuario = self.usuario.text().strip()
        tipo_acceso = self.combotipo.currentText().lower()
        contrasena = self.contrasena.text()
        if not usuario or not contrasena or not tipo_acceso:
            QMessageBox.warning(self, "Inicio de sesión", "Ingresa tu usuario, contraseña y tipo de acceso")
            return

        self.contrasena.clear()
        self.bt_iniciar.setEnabled(False)
        self.tarea = TareaLogin(usuario, contrasena, self)
        self.tarea.finished.connect(self.procesar_login)
        self.tarea.start()

    def procesar_login(self):
        tarea = self.tarea
        self.tarea = None
        self.bt_iniciar.setEnabled(True)
        if tarea.resultado is None: #type:ignore
           QMessageBox.warning(
               self, "Inicio de sesión", tarea.error or "No se pudo iniciar sesión." #type:ignore
           )
           self.contrasena.setFocus()
        else:
           guardar_sesion(tarea.resultado["access_token"]) #type:ignore
           self.perfil = tarea.resultado["usuario"] #type:ignore
           self.accept()
        tarea.deleteLater() #type:ignore

    def reject(self):
            if self.tarea is None:
                super().reject()

if __name__ == '__main__':
    import sys
    aplicacion = QApplication(sys.argv)
    ventana = ui_login()
    ventana.show()
    sys.exit(aplicacion.exec_())
