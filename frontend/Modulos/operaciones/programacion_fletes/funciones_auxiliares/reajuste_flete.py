from PyQt5 import uic #type:ignore
from PyQt5.QtCore import Qt
from PyQt5.QtGui import ( QIcon, QKeyEvent)
from PyQt5.QtWidgets import (QApplication, QDialog, QMessageBox)

# modulos carpetas
from generales.funcionesFormato import formatoTabla
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
from generales.funcionesGenerales import (combinacion_teclas, conectar_mayusculas, valida_campos_vacios, 
	validatorNumero)

# from Modulos.contentablas.contenido_fletes import contenidoFletes

qtCreatorFile = rtv("UI/operaciones/fletes/reajuste_flete.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 


class UiReajusteFlete(QDialog, ui_form):
	def __init__(self,funciones, parent= None):  
		super().__init__(parent)

		self.setupUi(self) 
		self.setWindowTitle("Re ajuste de flete")
		self.setWindowModality(Qt.WindowModal)
		self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
		self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)

		self.listaw = [self.nuevo_flete, self.motivo, self.bt_guardar]
		self.consultas = self.parent().consultas
		self.eventos()

	# .....................................................
	def keyPressEvent(self , a0=QKeyEvent):
		event = a0
		wfocus = QApplication.focusWidget()
		if event.key()==Qt.Key_Return or event.key()==Qt.Key_Enter :
			if wfocus in self.listaw: 
				ix = self.listaw.index(wfocus)
				if ix != len(self.listaw)-1:
					self.listaw[ix+1].setFocus()	
				if wfocus.objectName() == 'bt_guardar':
					self.guardar_operacion()

		QDialog.keyPressEvent(self, event)

	def eventos(self):
		self.bt_guardar.clicked.connect(self.guardar_operacion)
		self.llenar_data()
		self.iconos()
		
		validatorNumero(self, self.nuevo_flete, "[1234567890.]+")
		conectar_mayusculas(self.motivo)

	def iconos(self):
		self.bt_guardar.setIcon(QIcon(':/icons/guardar'))

	# -- Funciones ...............
	# ............................
	def llenar_data(self):
		cliente = self.parent().getCampo(3)
		placas = self.parent().getCampo(5)
		ruta = self.parent().getCampo(6)
		flete_actual = self.parent().getCampo(7)

		self.razon_social.setText(str(cliente))
		self.placas.setText(str(placas))
		self.ruta.setText(str(ruta))	

		self.razon_social.setCursorPosition(1)
		self.ruta.setCursorPosition(1)

		self.flete_actual.setText(str(flete_actual))
		
		self.nuevo_flete.setFocus()


	# -- Proceso de Operacion ......
	def validar_monto_facturado(self, facturado, nuevo_flete)-> bool:
		if nuevo_flete < float(facturado):
			QMessageBox.warning(self, 'Advertencia', 'Proceso cancelado : \n'
				'* Ajuste no puede realizarce.\n'
				'* Nuevo flete no puede ser menor al Facturado.')
			return True
		return False

	def validar_monto_cobrado(self, total_cobrado, nuevo_flete)-> bool:
		if nuevo_flete < total_cobrado:
			QMessageBox.warning(self, 'Advertencia', 'Proceso detenido  :\n'
				'* Nuevo flete no puede ser menor al importe cobrado.\n'
				'* Verifique la información.')
			return True
		return False

	def parsear_to_dict(self, rst):
		facturado, fletereal, factura, empresa, cobrado_ft, cobrado_pt= rst
		data = {
			'facturado':facturado,
			'fletereal':fletereal,
			'factura':factura,
			'empresa':empresa,
			'cobrado_ft':cobrado_ft,
			'cobrado_pt':cobrado_pt,
		}
		return data

	def guardar_operacion(self):
		if (valida_campos_vacios(self, self.frame_8)):
			return

		flete_actual = float(self.flete_actual.text().replace(',','').strip())
		nuevo_flete = float(self.nuevo_flete.text().replace(',', '').strip())

		# -- Extraemos mnontos facturado y real y total pagado ...
		id_registro = self.parent().get_asiento()
		rst = self.consultas().get_montos_separados((id_registro,))
		data = self.parsear_to_dict(rst[0])

		total_cobrado = float(data['cobrado_ft']) + float(data['cobrado_pt'])

		if total_cobrado > 0:
			# -- Validamos cobro parcial o completo en facturado y pactado ....
			if self.validar_monto_cobrado(total_cobrado, nuevo_flete):
				return	
		else:
			if self.validar_monto_facturado(data['facturado'], nuevo_flete):
				return

		# -- Procesamos reajuste : actualizando factura ventas y master Fletes ....
		data = rst[0]
		self.procesar_update_fletes(id_registro, data)

	def procesar_update_fletes(self, id_registro, data):
		# Guardar en tb nueva , para referencia ::
		param = [(id_registro, flete_actual, nuevo_flete, self.motivo.text().strip())]
		if not self.consultas().insert_referencias_reajuste(param):
			return

		# -- recalculamos todo las tablas involucradas ...
		param_ft = [(nuevo_flete, )]
		if not self.consultas().update_fletes_facturas():
			return

		QMessageBox.information(self, 'Informe', 'Reajuste procesado Correctamente')
		flete_formateado = format(nuevo_flete, '0,.2f') + " "
		self.parent().getTabla().item(self.parent().getFila(), 7).setText(flete_formateado)
		self.parent().mostrar_contenido_visor()

		
	