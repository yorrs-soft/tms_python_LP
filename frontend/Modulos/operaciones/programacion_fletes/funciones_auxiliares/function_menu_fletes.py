# import win32api
from datetime import datetime
from typing import TYPE_CHECKING

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (QMenu, QMessageBox)

from Modulos.Logistica.masterfletes.funciones_auxiliares.reajuste_flete import UiReajusteFlete
from generales.toolsutils.users_information import UsersInformation 
from generales.funcionesGenerales import (question_elimina,
		correlativoMaster_sinquiebre, updateCorrelativos_actualizado, seleccion_proceso)
from ..funciones_auxiliares.agregar_fecha import uiAgregarFecha
from ..registros.edicion_flete import EdicionFlete

if TYPE_CHECKING:
	from Modulos.Logistica.masterfletes.main_master import uiMainMaster


class funcionesMenuFletes():
	COLUMNA_STATUS = 7
	
	def __init__(self, consultas,  parent:"uiMainMaster"):
		self.parent = parent
		self.consultas = consultas
		self.variable_monto_factura_prov = 0

	# ......................................
	def getId(self):
		return self.parent.getCampo(0)
	
	# ......................................
	def listaSeleccion_registros (self):
		lista_ids = set()
		for item in self.parent.getTabla().selectedItems():
			fila = item.row()
			asiento = self.parent.getTabla().item(fila,0).text().strip()
			lista_ids.add((asiento,fila))

		ids = []
		l_rows = []
		for x in lista_ids:
			ids.append(x[0])
			l_rows.append((x[0], x[1]))
		ids = tuple(ids) + ('',)
		return ids, l_rows 


	def validaExists(self):
		rst = consultasMaster().sqlStatusRegistro(self.listaSeleccion_registros()[0]) #type:ignore
		if not rst:
			QMessageBox.warning(self, 'Advertencia', 'Registro ya no se encuentra en la Base de Datos'
							'\n* Fue eliminado por otro Usuario\n* Favor actualize la tabla.')
			return False

	def validarStatus(self, ids):
		rst = self.consultas().extrae_status_flete(ids)
		if not rst:
			QMessageBox.warning(self.parent, 'Advertencia', 'Registro ya no existe en la base de Datos  :\n'
								'* Ha sido eliminado por otro Usuario\n* Actualice la Tabla')
			return True

		estado, monto = rst[0]
		self.variable_monto_factura_prov = monto.replace(',', '')

		if estado in ['OK', 'OKP'] :
			if len(rst) == 1:
				QMessageBox.warning(self.parent, 'Advertencia','Registro ya esta Facturado\n* No se permite editar ni eliminar ningun atributo'
								'\n* Consulte al área de Facturación si el registro permite ser liberado')
				return True

		return False

	def validad_asociacion_liquidacion(self):
		rst = self.consultas().get_flete_asociado((self.getId(), ))

		if rst:
			QMessageBox.warning(self.parent, 'Advertencia', 'Proceso cancelado : \n\n'
				'Registro se encuentra asociado a : \n'
				f'* Liquidacion N° :  {rst[0][0]}\n\n'
				'Contacte al area de Liquidaciones.')
			return True
		return False

	# funciones concretas .........................................
	def eliminaRegistro(self):
		if self.parent.getFila() > -1:
			ids, _ = self.listaSeleccion_registros()

			if self.validad_asociacion_liquidacion(): return
			if self.validarStatus(ids): return
			# ----------------------------------------------

			if question_elimina(self.parent, 'Elimina', "¿ Seguro que desea eliminar el registro seleccionado ?\n\n"
							"Una vez eliminado no podra recuperar los datos? ") :
				if not self.consultas().deleteRegistro([(self.getId(),)]):
					return
				QMessageBox.information(self.parent, 'Informe', 'Registro eliminado correctamente')		
				self.parent.getTabla().removeRow(self.parent.getFila())
				self.parent.getTabla().setCurrentCell(self.parent.getFila(), 0)

	def editar_registro(self):
		if self.parent.getFila() > -1:
			ids, _ = self.listaSeleccion_registros()
			if self.validarStatus(ids):
				return

			EdicionFlete( self.parent)


	# ........................................
	def secuencia_ft_provisoria(self):
		return correlativoMaster_sinquiebre(self, 'ftprov', 'FT')

	def actualiza_secuencia(self, secuencia):
		updateCorrelativos_actualizado(self, int(secuencia) +1, 'ftprov')

	def validad_monto_porcentual_a_facturar(self)-> bool:
		# -- Validamos que se encuentre el 40% ddel valor a facturar o mayor  a cero....
		if float(self.variable_monto_factura_prov) <= 0:			
			QMessageBox.warning(self.parent, 'Advertencia', 'Este tipo de registro : \n'
			'Necesita que se le asigne el 40% a facturar')
			return True

		return False

	def generar_ft_provisional(self):
		ids, _ = self.listaSeleccion_registros()
		if self.validarStatus(ids):
			return
		
		if self.validad_monto_porcentual_a_facturar():
			return
		# -------------------------------------

		if question_elimina(self.parent, 'Elimina', "¿ Desea generar una Factura de provision para\n"
			" el registro seleccionado ?") :
			secuencia = self.secuencia_ft_provisoria() or []

			# -- Enviamos valores para crear una factura provision en Tabla factura_ventas ...
			rst = self.consultas().lista_registro_factura((ids[0],))
			ruc, empresa, flete_real, monto_a_facturar, moneda = rst	
			
			if monto_a_facturar in ["0", '-']:
				facturado = round(flete_real,2)
			else:
				facturado = round(float(monto_a_facturar.replace(',', '')), 2)

			# -- Array con data .....................
			lista_provisoria = [(
				secuencia[0], datetime.now(), int(ruc),	facturado, flete_real,
				 'CG', moneda, '-', empresa, 'PRV'
			)]

			lista_up = [(secuencia[0], 'OKP', ids[0])]
			# ........................................

			if not self.consultas().crear_ft_provisional(lista_provisoria):
				return
			if not self.consultas().update_status_mf(lista_up):
				return

			self.actualiza_secuencia(secuencia[1])
			QMessageBox.information(self.parent, 'Informe', f'Factura provisoria Nro : {secuencia[0]}\ncreada Correctamente')

			self.parent.getTabla().item(self.parent.getFila(),8).setText('OKP')


	def quitar_factura_provisional(self):
		ids, _ = self.listaSeleccion_registros()
		if self.parent.getCampo(8) != 'OKP':
			if self.validarStatus(ids):
				return

		# -- Validar si existe algun tipo de pago asociado al monto Facturado ...
		if self.validar_pago_ft_provisional():
			return

		if seleccion_proceso(self.parent, 'Extornar', "¿ Desea quitar la Factura provisional para\n"
			" el registro seleccionado ?") :
		
			# -- Eliminamos provision generada ....
			param = [(self.v_factura, self.v_empresa)]
			id_registro = [(ids[0],)]

			if not self.consultas().update_status_provision_mf(id_registro):
				return
			if not self.consultas().delete_provision_de_fv(param):
				return

			QMessageBox.information(self.parent, 'Informe', 'Registro extornado correctamente')
			self.parent.getTabla().item(self.parent.getFila(), 8).setText('NO')


	def extraer_numero_ft_provision(self):
		rst = self.consultas().search_ft_provision((self.getId(), ))
		if not rst:
			return []
		return rst

	def validar_pago_ft_provisional(self):
		self.v_factura, self.v_empresa = self.extraer_numero_ft_provision()
		rst = self.consultas().search_pago_ft_provision((self.v_factura, self.v_empresa))
		if rst:
			QMessageBox.warning(self.parent, 'Advertencia', 'Registro ya tiene un cobro asociado.\n'
				'* Se necesita liberar el registro desde Finanzas\n'
				'  para poder Quitar la Ft Provisionada')
			return True
		return False


	def abrir_reajuste_flete(self):
		self.ventana_re_ajuste = UiReajusteFlete(funcionesMenuFletes, self.parent)
		self.ventana_re_ajuste.show()

	# .........................................................
	# .........................................................
	def ventana_addfecha(self):	
		lista_ids, lista_rows  = self.listaSeleccion_registros()	
		if lista_rows == []:
			QMessageBox.warning(self.parent, 'Advertencia', 'Ningun elemento se ha seleccionado')
			return
		if self.validarStatus(lista_ids) :
			return
		ventana = uiAgregarFecha(lista_rows, self.parent)
		ventana.show()

	def quitar_fecha(self):
		lista_ids, lista_rows = self.listaSeleccion_registros()	
		if lista_rows == []:
			QMessageBox.warning(self.parent, 'Advertencia', 'Ningun elemento se ha seleccionado')
			return
		if self.validarStatus(lista_ids) :
			return

		if question_elimina(self.parent, 'Elimina Fecha', '¿ Seguro que desear quitar la fecha de\n los elementos seleccionados ?'):
			listaFechas = []
			for x in lista_rows:
				listaFechas.append((None, x[0]))
				self.parent.getTabla().item(x[1], 2).setText('')

			if not self.consultas().update_fecha(listaFechas):
				return
			QMessageBox.information(self.parent, 'Informe', 'Fecha quitada correctamente')
			self.parent.getTabla().setCurrentCell(lista_rows[0][1], 1)


	# PROCESO DE SOLPED TERCEROS ..........................
	# .....................................................
	def valida_solped_guia(self):
		param = self.getId()
		rst = self.consultas().exists_guia_solped((param,))

		if rst:
			QMessageBox.warning(self.parent, 'Advertencia', 'Proceso Cancelado  : \n'
				'* Guia seleccionada ya fue enviada a proceso de Solped.\n'
				'* Si desea revertirlo, Ingrese a Asignacion de solped pendientes')
			return True

	def valida_cliente_origen(self):
		param = self.getId()
		rst = self.consultas().search_cliente_registro((param,))

		if str(str(rst[0]).replace('.0', '')) in ['20512524380', '20563256380', '20606636556', '20604773459']:
			QMessageBox.warning(self.parent, 'Advertencia', 'Cliente Incorrecto\n'
				'* No se puede procesar una guia que tenga como Cliente a :\n'
				'    - Transcargo Paucars SRL\n'
				'    - Lotransa SAC\n'
				'    - Translogistic Paucar EIRL\n'
				'    - Paucar Internattional Trading EIRL'
				)
			return True


	def enviar_a_solped_terceros(self): 
		if self.valida_cliente_origen():
			return
		if self.valida_solped_guia():
			return

		if seleccion_proceso(self.parent, 'Service Request', 'Proceso Solped : \n'
				'--------------------------------------------------------\n'
				'¿ Desea enviar esta guia para ser procesada como\nun servicio Tercerizado. ?'):

			# -- Array de datos para insertar .....
			hoy = datetime.now()
			param = [(self.getId(), 'NO',  UsersInformation().users_Activo(), hoy)]
			if not self.consultas().send_a_solped(param):
				return
			QMessageBox.information(self.parent, 'Informe', 'Proceso generado Correctamente')




			