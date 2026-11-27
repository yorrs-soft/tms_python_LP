
class datosParaFiltro():
	def __init__(self, parent=None):
		self.parent = parent

	def campos_del_filtro(self):
		values = [
			'mf.fechac between',
			'mf.empresa',
			# 'YEAR(fechac)',
			# "DATE_FORMAT(fechac, '%m')",
			'gf1.tipoguia',
			'gf1.gserie',
			'gf1.gcorrel',

			# 'gf2.gserie',
			# 'gf2.gcorrel',

			'clientes.razonsocial',
			'mf.tipo_registro',
			'mf.tracto',
			'mf.acoplado',
			'mf.cambio',
			'cd1.nombres',
			'cd1.apellidos',
			'cd2.nombres',
			'cd2.apellidos',
			'detalle',
			'mf.pcarga',
			'mf.pdescarga',
			'mf.st_ft',
			'mf.id_factura',
			# 'mf.remit_requer',
		]
		return values

	def array_dict_con_valores(self, datos):
		return {key: value for key, value in zip(self.campos_del_filtro(), datos)}
				
	def texto(self, elemento):
		return str(elemento.text().strip())
	
	def valor_combo(self, elemento, tipo, extra):
		# tipo = 0 para currentindex, 1 para currenteText
		# extra = 0 para nada, 1 para agregar dos ceros al valor
		if tipo == 0:
			if elemento.currentIndex() < 1:
				valor_campo = ''
			else:	
				valor_campo = str(elemento.currentIndex())
				if extra == 1:
					valor_campo = str(elemento.currentIndex()).zfill(2)
		if tipo == 1:
			valor_campo = str(elemento.currentText())
		return valor_campo
		
	def extraer_valores(self):
		dic_status = {'1' : 'OK', '2': 'NO', '3': 'OKP'}
		dic_descarga = {'1' : '0', '2': '1'}
		inicio = self.parent.fecha_ini.dateTime().toString('yyyy/MM/dd')
		fecha_final = self.parent.fecha_fin.dateTime().toString('yyyy/MM/dd')

		if self.parent.combo_tipo_guia.currentText() == 'Transp.':
			tipo_guia = 'TRANSPORTISTA'
		else:
			tipo_guia = 'REMITENTE'

		lista_campos_form = [
			[inicio, fecha_final],
			self.valor_combo(self.parent.combo_empresa, 0, 0),
			tipo_guia,
			self.texto(self.parent.serie),
			self.texto(self.parent.correl),

			# self.texto(self.parent.serie_remit),
			# self.texto(self.parent.correl_remit),

			self.texto(self.parent.razon),
			self.parent.combo_registro.currentText(),
			self.texto(self.parent.tracto),
			self.texto(self.parent.acoplado),
			self.texto(self.parent.cambio),
			self.texto(self.parent.conductor),
			self.texto(self.parent.conductor_last),
			self.texto(self.parent.reemplazo),
			self.texto(self.parent.reemplazo_last),
			self.texto(self.parent.detalle),
			self.texto(self.parent.origen),
			self.texto(self.parent.destino),
			dic_status.get(self.valor_combo(self.parent.combo_status, 0, 0), ''),
			self.texto(self.parent.factura),
			# dic_descarga.get(self.valor_combo(self.parent.combo_descarga, 0, 0), '')
		]

		param_filtros = self.array_dict_con_valores(lista_campos_form)
		self.parent.modelo.set_valores_filtro(param_filtros)
		return param_filtros
