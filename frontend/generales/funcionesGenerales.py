import json 
import math
from datetime import datetime, time, timedelta, date
from os import remove, path
import os
from operator import itemgetter
from time import time, sleep

from unidecode import unidecode
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtGui import (QFont, QIcon, QMovie, QPalette, QBrush, QColor, QPixmap, QRegion, QClipboard,
                         QRegExpValidator, QKeySequence)
from PyQt5.QtCore import (QSize, Qt, QDate, QRegExp)
from PyQt5.QtWidgets import ( QLabel, QGridLayout, QTableWidget,
     QWidget, QDialog, QLineEdit, QDateEdit, QToolButton, QInputDialog, QTableWidgetItem, QMessageBox, 
     QShortcut, QCompleter, QComboBox)

# import Entidades.referencias_globales  as eg
from Modulos.Herramientas.visor_registros.procesa_vista_detalle import ProcesaVistaDetalle
from generales.colores_app import ColoresApp
import generales.funcionesFormato as fmt
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv

# -- refactorizcion de codigo ------------------------------
# ----------------------------------------------------------
_colores_app = ColoresApp()

# --- Funciones para tecla presionada .............
# .................................................
def manejar_tecla_enter(self, lista, wfocus):
    if wfocus not in lista:
        return
    
    ix = lista.index(wfocus)
    # Salto al siguiente input si no es el último
    if ix < len(lista) - 1:
        lista[ix + 1].setFocus()


def manejar_tecla_escape(self, parent_main, vista_lateral=None):
    # Si hay una vista previa abierta, bloqueamos el escape
    if parent_main.isChecked_vista_pdf() or parent_main.isChecked_vista_detalle():
        return
        
    activa = parent_main.mdi.activeSubWindow()
    if activa:
        activa.close()

    # # -- Cerramos ventana lateral si queda en memoria ..
    # if vista_lateral: 
    #   vista_lateral.cerrar_subventana_activa() 


def fecha_actual(nameQdate):
    vfalor_fecha = datetime.now()
    # nameQdate.setDate(QDate.fromString(fecha_texto, "dd/MM/yyyy"))
    nameQdate.setDate(vfalor_fecha) 


def valida_campos_vacios(self, frames):
    if not isinstance(frames, list):
        frames = [frames] 

    for frame in frames:
        for x in frame.findChildren((QLineEdit, QComboBox)):
            if not x.isVisible() or not x.isEnabled():
                continue

            if isinstance(x, QLineEdit):
                    
                if x.text().strip() == "":  
                    mensaje_vacio(self)
                    x.setFocus()
                    return True
                    
            elif isinstance(x, QComboBox):
                if x.currentIndex() == -1 :
                    texto_combo = x.currentText().upper()
                    mensaje_vacio(self)
                    x.setFocus()
                    return True

    return False
    

def mensaje_vacio(self):
    return QMessageBox.warning(self, "Advertencia", 'Información Incompleta - Verifique')
    


def alerta (Nelemento):
    Nelemento.setStyleSheet("background:#f9f999; background-image : url(':/icons/alerta'); background-repeat:no-repeat; background-position:right ; height: 20px")
    Nelemento.setFocus()

def alerta_color(Nelemento):
    # Nelemento.setStyleSheet("background: #F5B7B1 ; background-image : url(':/icons/alerta'); background-repeat:no-repeat; background-position:right ; height: 20px".format(color))
    Nelemento.setStyleSheet("background: #F5B7B1")
    Nelemento.setFocus()
    

def sinalerta (Nelemento):
    Nelemento.setStyleSheet(" border-radius:2px; color:#2C3E50 ; height: 20px")
    # border:1px solid #ABB2B9;


def validatorNumero (Nelemento, condicionante):
    Nelemento.setValidator(QRegExpValidator(QRegExp(condicionante),Nelemento))


def clear_form(nframe):
    for x in nframe.findChildren(QWidget):
        if type(x) == QLineEdit:
            x.setText('- -')
        if type(x) == QComboBox:
            x.setCurrentIndex(-1)

def clear_form_vacio(nframe):
    for x in nframe.findChildren(QWidget):
        if type(x) == QLineEdit:
            x.setText('')
        if type(x) == QComboBox:
            x.setCurrentIndex(-1)

def formato_moneda (Nelemento):
    try:
        formatomonto = format(float(Nelemento.text()),'0,.2f')
        Nelemento.setText(str(formatomonto))
    except:
        pass

def formato_decimal(elemento, decimal=2):
    try:
        formato = format(float(elemento.text()),f'0,.{decimal}f')
        elemento.setText(str(formato))
    except:
        pass

def formato_moneda_especial(self, Nelemento):
    try:
        formatomonto = format(float(Nelemento.text()),'0,.4f')
        Nelemento.setText(str(formatomonto))
    except:
        pass

 # -- conversion a mayusculas mejorado ....
def texto_mayusculas_logica(qfocus, valorTexto):
    cursor_pos = qfocus.cursorPosition()
    texto_mayus = valorTexto.upper()

    if qfocus.text() != texto_mayus:    
        qfocus.setText(texto_mayus)
        qfocus.setCursorPosition(cursor_pos)

def conectar_mayusculas(qlineedit):
    def handler(valorTexto):
        qlineedit.blockSignals(True) 
        texto_mayusculas_logica(qlineedit, valorTexto)
        
        qlineedit.blockSignals(False)

    qlineedit.textChanged.connect(handler)



def setitemTabla (self , param_valor , dato , alineacion, colorB=None, colorF=None, tachado=False, data_obj=None):
    if colorF is None:
        colorF = _colores_app.color_letra
    if colorB is None:
        colorB = _colores_app.color_celdas_tb

    dictalin = {'I' : Qt.AlignLeft,'D'  : Qt.AlignRight, 'C' : Qt.AlignCenter }
    
    item =QTableWidgetItem(str(dato))
    item.setBackground(QBrush(QColor(colorB)))
    item.setForeground(QBrush(QColor(colorF)))
    
    item.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable )
    item.setTextAlignment(Qt.AlignVCenter | dictalin[alineacion] ) #type:ignore

    if tachado:
        fuente = item.font()
        fuente.setStrikeOut(True)
        item.setFont(fuente)

    # --- AGREGADO: LA MOCHILA MÁGICA ---
    # Si nos pasan un objeto, lo guardamos oculto en el item
    if data_obj is not None:
        item.setData(Qt.UserRole, data_obj)

    return item

def setitemTabla_color (self , param_valor , dato , alineacion, colorB=None, 
        colorF=None, tachado=False, data_obj=None):
    if colorF is None:
        colorF = _colores_app.color_letra
    if colorB is None:
        colorB = _colores_app.color_celdas_tb
        
    dictalin = {'I' : Qt.AlignLeft,'D'  : Qt.AlignRight, 'C' : Qt.AlignCenter }
    item =QTableWidgetItem(str(dato))
    item.setBackground(QBrush(QColor(colorB)))
    item.setForeground(QBrush(QColor(colorF)))
    
    item.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable )
    item.setTextAlignment(Qt.AlignVCenter | dictalin[alineacion] ) #type:ignore

    if tachado:
        fuente = item.font()
        fuente.setStrikeOut(True)
        item.setFont(fuente)

    # --- AGREGADO: LA MOCHILA MÁGICA ---
    # Si nos pasan un objeto, lo guardamos oculto en el item
    if data_obj is not None:
        item.setData(Qt.UserRole, data_obj)

    return item

def parteDecimal(self, valor):
    vdecimal = math.modf(valor)
    return vdecimal



def validar_texto_completer(qline_edit):
    completer = qline_edit.completer()
    
    # Si el input no tiene completer o está vacío, no hay nada que validar
    if not completer or not qline_edit.text():
        return False

    texto_actual = qline_edit.text()
    
    # Extraemos la lista nativa de Python del modelo
    opciones = completer.model().stringList()

    # Respetamos si tu completer fue configurado como CaseInsensitive
    if completer.caseSensitivity() == Qt.CaseInsensitive:
        texto_actual = texto_actual.lower()
        opciones = [item.lower() for item in opciones]

    return texto_actual in opciones

def valida_input_autocompletado(qline, buttons=[]):
    es_valido = validar_texto_completer(qline) 

    if not isinstance(buttons, list):
        buttons = [buttons]
    
    if es_valido:
        sinalerta(qline)
        boleano = True
    else:
        alerta(qline)
        boleano = False

    if buttons:
        for x in buttons:   
            x.setEnabled(boleano)


# combos ............................................ |

def ubica_index_combo(self, param, namecombo):
    cantidad_combo = len(namecombo)     
    lista_combo = [namecombo.itemText(x) for x in range(0, cantidad_combo)]
    index_listacombo = lista_combo.index(param)
    namecombo.setCurrentIndex(index_listacombo)


def seleccion_proceso(self, titulo, mensaje):
    elegir = QMessageBox(self)
    elegir.setWindowTitle(titulo)
    elegir.setIcon(QMessageBox.Question)
    elegir.setText(mensaje)
    botonSi = elegir.addButton("Si", QMessageBox.YesRole)
    botonCancelar = elegir.addButton("No", QMessageBox.NoRole)
    # elegir.setStandardButtons(QtWidgets.QMessageBox.Ok | QtWidgets.QMessageBox.Cancel)
    elegir.setDefaultButton(botonCancelar)
    # elegir.setEscapeButton(botonCancelar)

    elegir.exec_()
    if elegir.clickedButton() == botonSi:
        return True
    else:
        return False




def ruta_por_modulo(self, param):
    cnx.fnconexionBd(self)
    cnx.fncursor(self)
    try:
        self.cursor.execute(" SELECT nameruta from rutas_pdf where usuario= %s", (param,))
        rst = self.cursor.fetchone()
    except:
        error_sistema(self)
        return False
    finally:
        self.cursor.close()
        self.conMysql.close()

    if not rst:
        QMessageBox.warning(self, 'Operacion Cancelada :', 'Ruta para este módulo no se encontro en la Base de Datos\n'
                            'Consulte con su Administrador de Soporte')
        return False
    return rst

def ruta_por_modulo_sinMsje(self, param):
    cnx.fnconexionBd(self)
    cnx.fncursor(self)
    try:
        self.cursor.execute(" SELECT nameruta from rutas_pdf where usuario=%s", (param,))
        rst = self.cursor.fetchone()
    except:
        error_sistema(self)
        return False
    finally:
        self.cursor.close()
        self.conMysql.close()
    if not rst:
        return ('vacio')
    return rst[0]

def correlativoMaster_periodo(self, campo, idr):
    cnx.fnconexionBd(self)
    cnx.fncursor(self)
    try:
        self.cursor.execute("select *from secuencia where ntabla ='{}' LIMIT 1".format(campo))
        rst = self.cursor.fetchone()
    except:
        error_sistema(self)
        return
    finally:
        self.cursor.close()
        self.conMysql.close()

    if rst:
        corrl = rst[1]
        aperiodo = date.today()
        periodo = aperiodo.year
        clmaster = idr + str(periodo) + "-" + str(corrl.zfill(5)) 
        return clmaster ,corrl



def ordenar_columna_tabla(ntabla, columna):
    current_order = ntabla.horizontalHeader().sortIndicatorOrder()
    new_order = current_order if current_order == 1 else 0
    ntabla.sortByColumn(columna, new_order)

def ordenar_columna_modelo(ntabla, columna, proxy_model):
    current_order = ntabla.horizontalHeader().sortIndicatorOrder()
    new_order = current_order if current_order == Qt.DescendingOrder else Qt.AscendingOrder
    proxy_model.sort(columna, new_order)



def combinacion_teclas(self, tclcombinacion, nameFuncion) :
    self.short_open = QShortcut(QKeySequence(tclcombinacion),self)
    self.short_open.activated.connect(nameFuncion)

def dividir_texto(texto, longitud_maxima, tipo):
    palabras = texto.split()
    lineas = []
    linea_actual = ""

    for palabra in palabras:
        if len(linea_actual) + len(palabra) + 1 <= longitud_maxima:
            if linea_actual:
                linea_actual += " "
            linea_actual +=  palabra
        else:
            lineas.append(linea_actual)
            if tipo == 'IND':
                linea_actual = ' ' +  palabra
            else:
                linea_actual = '    ' +  palabra
        
    if linea_actual:
        lineas.append(linea_actual)

    return "\n".join(lineas)

def limpiar_directorio(folder_path):
    try:
        file_directorio = os.listdir(folder_path)
        for file in file_directorio:
            try:
                os.remove(folder_path + file)
            except:
                pass
    except:
        pass
