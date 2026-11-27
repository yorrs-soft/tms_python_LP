from datetime import datetime

from generales.funcionesGenerales import (correlativoMaster_periodo, 
										updateCorrelativos_actualizado, recorre_Tablas_master)
from generales.toolsutils.users_information import UsersInformation

class generaArrayDatos():
	def __init__(self, parent=None):
		self.parent = parent

	def search_secuencia(self):
		return correlativoMaster_periodo(self, 'masterf', 'M')

	def update_correl(self, valor):
		updateCorrelativos_actualizado(self, valor+1, 'masterf')

	# info guardado .............................
	def array_registro_insert(self):
		secuencia = self.search_secuencia()
		value = {
			'id_reg' : secuencia[0],
			'id_factura' : 'SNUMERO',
			'rucr' : self.parent.rucr.text(),
			'rucd' : self.parent.rucd.text(),
			'fechac' : datetime.strptime(self.parent.fecha.text(), '%d/%m/%Y'),
			'tracto' : self.parent.tracto.text(),
			'acoplado' : self.parent.acoplado.text(),
			'cambio' : self.parent.cambio.text(),
			'conductor' : self.parent.licencia.text(),
			'reemplazo' : self.parent.lreemplazo.text(),
			'detalle' : self.parent.detalle.text(),
			'pcarga' : self.parent.origen.text(),
			'pdescarga' : self.parent.destino.text(),
			'flete' : self.parent.sub_total.text().replace(',',''),
			'mfactura' : self.parent.mfactura.text().replace(',',''),
			'estiba' : self.parent.estiba.text().replace(',',''),
			'desestiba' : self.parent.desestiba.text().replace(',',''),
			'falso_flete ' : self.parent.falso_flete.text().replace(',',''),
			'st_ft' : 'NO',
			'empresa' : str(self.parent.combo_empresa.currentIndex()+1),
			'tipo_registro' : str(self.parent.combo_tipo_reg.currentText()),
			'moneda_mf' : str(self.parent.combo_moneda.currentText())
		}

		fecha_mes = self.parent.fecha.date().month()

		# values_2 = {
		# 	'id_reg' : secuencia[0],
		# 	'id_ruc' : self.parent.rucr.text(),
		# 	'fechac' : datetime.strptime(self.parent.fecha.text(), '%d/%m/%Y'),
		# 	'tracto' : self.parent.tracto.text(),
		# 	'acoplado' : self.parent.acoplado.text(),
		# 	'cambiot' : self.parent.cambio.text(),
		# 	'tunidad' : '-',
		# 	'tconductor' : self.parent.conductor.text(),
		# 	'detalle' : self.parent.detalle.text(),
		# 	'tservicio' : 'NACIONAL',
		# 	'pcarga' : self.parent.origen.text(),
		# 	'pdescarga' : self.parent.destino.text(),
		# 	'clientefinal' : self.parent.razonr.text(),
		# 	'flete' : self.parent.total.text().replace(',',''),
		# 	'id_factura' : 'SNUMERO',
		# 	'st_ft' : 'NO',
		# 	'reemplazo' : self.parent.lreemplazo.text(),
		# 	'observaciones' : self.parent.mfactura.text(),
		# 	'ref_mes' : fecha_mes
		# }
		return value, secuencia

	def array_tipo_registro(self, secuencia):
		values = [(
			secuencia,
			self.parent.combo_tipo_reg.currentText(),
			)]
		return values

	def arary_adicionales(self, valor):
		rst =recorre_Tablas_master(self, self.parent.getTabla())
		value = []
		for x in rst:
			value.append((
				valor,
				x[0],
				x[1],
				x[2],
			))
		return value

	# repintado tabla .............
	def repaint_table(self, asiento):
		fecha = datetime.strptime(self.parent.fecha.text(), '%d/%m/%Y')
		guias = self.parent.lista_guias
		lguias = [] 
		for x in guias:
			if x[0] == 'GUIA TRANSPORTISTA':
				lguias.append(str(x[1]) + ' - ' + str(x[2]))
		datos_guias = '\n'.join(lguias)
		
		if self.parent.acoplado.text() == 'NO APLICA': 
			placas = self.parent.tracto.text()
		else:
			placas = self.parent.tracto.text() + " / " + self.parent.acoplado.text()

		value = [(
			asiento,
			datetime.strftime(fecha, '%d-%m-%Y'),
			'',
			self.parent.razonr.text().strip(),
			# self.parent.label_guia.text().strip(),
			datos_guias,
			placas,
			str(self.parent.origen.text()) + ' - '  + str(self.parent.destino.text()),
			self.parent.total.text().replace(',',''),
			'NO',
			self.parent.combo_empresa.currentText(),
			self.parent.conductor.text(),
			self.parent.detalle.text(),
			'--',
			'NO'
		)]
		return value

	# arrays edicion ......................
	def array_registro_edicion(self, asiento):
		value = [(
			self.parent.rucr.text(),
			self.parent.rucd.text(),
			datetime.strptime(self.parent.fecha.text(), '%d/%m/%Y'),
			self.parent.tracto.text(),
			self.parent.acoplado.text(),
			self.parent.cambio.text(),
			self.parent.licencia.text(),
			self.parent.lreemplazo.text(),
			self.parent.detalle.text(),
			self.parent.origen.text(),
			self.parent.destino.text(),
			self.parent.sub_total.text().replace(',',''),
			self.parent.mfactura.text().replace(',', ''),
			self.parent.estiba.text().replace(',',''),
			self.parent.desestiba.text().replace(',',''),
			self.parent.falso_flete.text().replace(',',''),
			str(self.parent.combo_empresa.currentIndex()+1),
			str(self.parent.combo_tipo_reg.currentText()),
			str(self.parent.combo_moneda.currentText()),
			asiento,
		)]
		return value

	def array_toneladas_edicion(self, asiento):
		value = [(
			self.parent.cant.text().strip(),
			self.parent.tonelada.text().strip(),
			asiento
		)]
		return value
	
	def array_edicion_tipo_registro(self, asiento):
		value = [(
			self.parent.combo_tipo_reg.currentText(),
			asiento
		)]
		return value

	def array_trigger_edicion(self, asiento):
		value = [(
			asiento, 
			UsersInformation().users_Activo(),
			datetime.now(),
			'UPDATE'
		)]
		return value