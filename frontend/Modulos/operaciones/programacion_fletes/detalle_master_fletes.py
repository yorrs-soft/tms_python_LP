from datetime import datetime
from time import time, sleep
import os

from PyQt5 import uic
from PyQt5.QtCore import (Qt, QPropertyAnimation, QMimeData, QUrl)
from PyQt5.QtGui import QIcon, QFont, QDrag, QPixmap, QImage
from PyQt5.QtWidgets import (QDialog, QMenu,QActionGroup, QAction, QMessageBox, QMdiSubWindow, QToolButton,
						 QFrame, QSizePolicy, QFileDialog, QVBoxLayout)

from generales.funcionesFormato import formatoTabla
from generales.funcionesGenerales import (clear_form2, formato_moneda, extrae_mes, extrae_periodo, 
										listaMeses, ruta_por_modulo)
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv 
from Modulos.Herramientas.carga_files.factory_file import factoryFile
from Modulos.Herramientas.menu_contextual.menu_contextual_update import MenuContextualTablas, runMenuContextual
from Modulos.Herramientas.historiales_varios.info_financiera_flete import UiMainDetalleFinanzas

from ..fletes_asociados.main_fletes_asociadas import UiMainFletesAsociados

qtCreatorFile = rtv("UI/operaciones/fletes/detalle_flete.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class UiDetalleMasterFletes(QDialog, ui_form):
	def __init__(self,  parent=None):  
		QDialog.__init__(self, parent) 	
		ui_form.__init__(self) 
		
		self.parent = parent
		self.parent_main = parent
		self.setupUi(self) 
		self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
		self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)
		# self.setWindowFlag(Qt.FramelessWindowHint, True)
		self.consultas = parent.consultas
		self.tabla = parent.tabla
		self.status_ft = 'NO'
		self.param_file = factoryFile('','', self)
		self.ruta_modulo = ruta_por_modulo(self, 'FACTURAS')

		self.setObjectName("UiDetalleMasterFletes")
		self.establece_posicion()
		self.eventos()
	
	# .....................................
	# .....................................
	def resizeEvent(self, event):
		self.establece_posicion()

	def establece_posicion(self):
		pass
		# ancho = self.width()*0.88
		# self.frame_2.setFixedWidth(ancho)

	def getId(self):
		return self.parent.getCampo(0)

	def get_id_empresa(self):
		values = {
			'Transcargo':'1',
			'Lotransa':'2',
			'Translogistic':'3',
			'Paucar Inter':'4',
		}
		return values.get(self.label_empresa.text().strip())

	def getFila(self):
		return self.tb_factura.currentRow()

	def getCampo(self, columna):
		return self.tb_factura.item(self.getFila(), columna).text().strip()

	def get_fecha(self):
		return self.getCampo(3)

	def get_factura(self):
		return self.getCampo(0)

	def keyPressEvent(self , event):
		if event.key()==Qt.Key_Escape :
			event.ignore()
		# QDialog.keyPressEvent(self, event)

	def sin_resultados(self, boleano):
		self.frame_2.setVisible(boleano)
		self.frame_cabecera.setVisible(boleano)
		self.label_resultado.setVisible(not boleano)

	def eventos(self):
		formatoTabla(self.tb_factura, (80, 90, 0, 0, 0), self)
		formatoTabla(self.tb_guias, (110, 117), self)
		formatoTabla(self.tb_adicionales, (95, 110), self)
		self.iconos()
		self.bt_factura.clicked.connect(self.ver_factura)
		self.bt_finanzas.clicked.connect(self.ventana_info_finanzas)
		self.parent.signal_clear.connect(self.limpiar_detalle)
		self.bt_fletes_asociados.clicked.connect(self.ventana_fletes_asociados)

	def iconos(self):
		self.bt_factura.setIcon(QIcon(':/icons/lupa'))
		self.bt_fletes_asociados.setIcon(QIcon(':/icons/atras'))
		self.bt_finanzas.setIcon(QIcon(':/icons/pagos'))

	# ventanas varias .................		
	def ventana_info_finanzas(self):
		self.ventana_info = UiMainDetalleFinanzas('FACTURA', self)
		if self.ventana_info.cargar_datos() :
			return
		self.ventana_info.show()

	def ventana_fletes_asociados(self):
		self.ventana_asociados = UiMainFletesAsociados(tipo=self.getCampo(4), parent=self)
		self.ventana_asociados.show()

	def llenar_detalle_modulo(self):
		self.frame_19.setVisible(False)
		self.status_ft = self.parent.getCampo(8)
		
		if self.parent.getFila() == -1:
			return
		rst = self.consultas().lista_master_fletes_detalle((self.parent.getCampo(0),))

		if not rst:
			return
		for x in rst:
			self.origen.setText(str(x[1]))
			if x[2] == 'NINGUNO':
				self.cliente_final.setText('- -')
			else:
				self.cliente_final.setText(str(x[2]))		
			self.detalle.setText(str(x[3]))
			self.tipo_registro.setText(str(x[4]).upper())
			self.placas.setText(str(x[5]))
			self.cambio.setText(str(x[6]))
			self.tipo.setText(str(x[7]))
			self.conductor.setText(str(x[8]))
			self.reemplazo.setText(str(x[9]))
			self.flete.setText(str(x[10]))
			self.estiba.setText(str(x[11]))
			self.desestiba.setText(str(x[12]))
			self.falso.setText(str(x[13]))
			self.sub_total.setText(str(x[14]))
			try:
				self.total.setText(str(x[14]*1.18))
			except:
				pass
			self.monto_facturado.setText(str(x[15])) 
			self.moneda.setText(str(x[19]))

		self.label_empresa.setText(str(self.parent.getCampo(9)))
		self.label_razon.setText(str(self.parent.getCampo(3)))
		self.detalle.setCursorPosition(0)

		
		if rst[0][16] == None:
			self.frame_19.setVisible(False)
		else:
			self.frame_19.setVisible(True)
			self.llena_tabla_adicional()

		# configuracion de datos ..............
		rst_parcial =  self.consultas().lista_facturas_parciales((self.getId(),))

		self.botones_enabled(True)
		self.mostrar_ocultar_rst(False, '')
		self.llena_tabla_detalle(rst[0][17])
		
		if self.status_ft in ['OK', 'OKP' , 'PRC']:
			self.llena_tabla_facturas(rst_parcial)
		if self.status_ft == 'NO':
			self.llena_tabla_facturas(rst_parcial)
			self.mostrar_ocultar_rst(True, 'Pendiente')
		self.calcular_saldo_flete(rst[0][19], rst_parcial)
	
		formato_moneda(self, self.flete)
		formato_moneda(self, self.sub_total)
		formato_moneda(self, self.total)
		formato_moneda(self, self.total)
		formato_moneda(self, self.monto_facturado)

	def calcular_saldo_flete(self,  moneda, rst_parcial):
		self.label_pdte.setText(' S/   0.00')
		self.label_pdte.setStyleSheet("")

		if rst_parcial :
			rst = self.consultas().monto_flete_atendido((self.getId(),))
			
			if not rst:
				return

			parcial = rst[0][0]
			total = self.total.text().strip().replace(',','')

			vmon = 'USD'
			if moneda == 'SOL':
				vmon = 'S/  ' 
			saldo = round(float(total) - float(parcial), 2)
			texto_formateado = f"{vmon}   {saldo:,.2f}"
			if float(saldo) > 0: 
				self.label_pdte.setText(texto_formateado)
				self.label_pdte.setStyleSheet("background: #e3d532; border-radius:2px; padding-left:3px")

	def mostrar_ocultar_rst(self, boleano, valor):	
		self.label_rst.setVisible(boleano)
		self.label_rst.setText(valor)
	
	def botones_enabled(self, boleano):
		self.bt_factura.setEnabled(boleano)
		self.bt_finanzas.setEnabled(boleano)
		self.bt_fletes_asociados.setEnabled(boleano)
		if self.status_ft == 'NO':
			self.bt_factura.setEnabled(not boleano)
			self.bt_finanzas.setEnabled(not boleano)
			self.bt_fletes_asociados.setEnabled(not boleano)

	# ...................................
	def llena_tabla_facturas(self, rst_parcial):
		param = self.getId()

		if not rst_parcial:
			rst = self.consultas().lista_facturas_agrupadas((param,))
		else:
			rst = rst_parcial		
		
		self.tb_factura.horizontalHeader().setVisible(False)
		self.tb_factura.setRowCount(0)
		if not rst:
			return
		if rst[0][0]=='SNUMERO':
			self.tb_factura.setFixedHeight(73)
			return
		self.tb_factura.setFixedHeight(95)

		rst.sort(key=lambda x: x[0])
		self.tabla().llenar_tabla_facturas_juntas(self.tb_factura, rst, 0)
		self.tb_factura.setCurrentCell(0,0)
			
	def llena_tabla_detalle(self, rst):
		lista_guias = rst.split(', ')
		tupla_guias = []
		for x in lista_guias:
		    tipo = x[:14]
		    if tipo == 'GUIA REMITENTE':
		        tupla_guias.append((tipo.title(), x[15:]))
		    else:
		        tupla_guias.append((x[:18].title(), x[19:]))

		tupla_guias.sort(key=lambda x : x[0], reverse=True)
		self.tb_guias.setRowCount(0)
		self.tabla().llenar_tabla_detalle(self.tb_guias, tupla_guias, 0)

	def llena_tabla_adicional(self):
		rst = self.consultas().lista_master_adicionales((self.parent.getCampo(0),))
		if not rst:
			return
		self.tb_adicionales.setRowCount(0)
		self.tabla().llenar_tabla_adicional(self.tb_adicionales, rst, 0)

	# def llenar_guias(self):
	# 	rst = self.consultas().serach_guias_orden((self.parent.getCampo(8),))
	# 	self.tb_guias_orden.setRowCount(0)
	# 	if not rst:
	# 		return
	# 	self.tabla().tabla_guias_orden(self.tb_guias_orden, rst, 0)

	# mostrar_documentos .................
	def ruta_file(self):
		if self.parent.getFila() >-1:
			fecha = self.get_fecha()
			mes = extrae_mes(fecha)
			name_mes = listaMeses(self)[int(mes)-1]
			periodo = extrae_periodo(fecha)
			empresa = self.label_empresa.text().upper()
			name_file =  empresa + '/' + periodo + '/' + name_mes + '/' + self.get_factura() + '.pdf'
			return name_file
		else:
			return 'Not_Found'

	def ver_factura(self):
		if self.parent.getFila() == -1:
			return
		self.param_file.reasignar_rutas([self.ruta_modulo[0], self.ruta_file()])
		self.param_file.zoom_facturas()
		self.param_file.mostrar_file_pdf_flotante('Factura')	

	def limpiar_detalle(self):
		if self.placas.text() == '':
			return
		clear_form2(self, self.frame_4)
		self.tb_guias.setRowCount(0)
		self.tb_adicionales.setRowCount(0)
		self.label_empresa.setText('- -')
		self.label_razon.setText('- -')
		self.bt_factura.setEnabled(False)
		self.bt_fletes_asociados.setEnabled(False)
		self.bt_finanzas.setEnabled(False)
		self.label_rst.setText('')
		self.tb_factura.setRowCount(0)
