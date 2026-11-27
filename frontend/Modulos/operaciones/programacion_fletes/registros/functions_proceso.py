from PyQt5.QtCore import (Qt)
from PyQt5.QtGui import QIcon, QFont
from PyQt5.QtWidgets import (QMessageBox, QToolButton, QSizePolicy, QLineEdit)

from generales.funcionesGenerales import (alerta, sinalerta, texto_to_mayusculas,
								 texto_mayusculas, valida_campos_vacios, 
								 formato_moneda, formato_moneda_especial, 
								 updateCorrelativos_actualizado, correlativoMaster_periodo)

class functionsProceso():
	def __init__(self, parent=None):
		self.parent = parent
		self.consultas = parent.consultas
		self.listaw = parent.listaw
		self.lista_ton = []
	# Operaciones Generales ..................................
	# ........................................................
	# validar informacion segun ruc ingresado.
	def razon_social_vacia(self):
		if self.parent.rucr.text() == '':
			self.parent.razonr.setText("")

	def buscar_razon_social(self, tipo=None):
		valor = self.parent.sender()
		if isinstance(valor, QLineEdit):
			pass
		else:
			if tipo == 1:
				valor = self.parent.rucr
			else:
				valor = self.parent.rucd
		
		ix = self.listaw.index(valor)
		rst = self.consultas().search_razon_social((valor.text(),))

		sinalerta(self, valor)
		self.listaw[ix+1].setText("")
		self.parent.setWindowTitle(f"Registro - Edicion Flete  :")

		# .............................................
		if ix == 3:
			self.busca_tipo_registro() 
			self.parent.lista_adicionales = []
			self.parent.tabWidget.setTabEnabled(2, False)
			self.parent.getTabla().setRowCount(0)
			self.parent.variable_datos_adicionales = '00'
		# .............................................
		if not rst:
			alerta(self, valor)
			return
		# .............................................
		if rst[1] != 'NN': 
			self.parent.variable_datos_adicionales = '01'
		# .............................................
	
		self.listaw[ix+1].setText(str(rst[0]))
		self.parent.setWindowTitle(f"Registro - Edicion Flete  :  {self.parent.razonr.text().title()}")
		self.parent.validate_guide_window()

	def valida_ruc_empresa(self):
		if self.parent.razonr.text() != "" and self.parent.combo_empresa.currentIndex() > -1:
			self.parent.bt_guardar.setEnabled(True)
		else:
			self.parent.bt_guardar.setEnabled(False)
			return True

	def valida_datos_ruc(self):
		if self.valida_ruc_empresa():
			return
		# ..................................
		# self.busca_tipo_registro() 
		self.valida_tab_adicionales()
		self.carga_tipo_registro()
	
	def activa_check(self):
		if self.parent.rucr.text() == '20100015103' or self.parent.rucr.text() == '20128847881':
			self.parent.check_prov.setEnabled(True)
		else:
			self.parent.check_prov.setEnabled(False)
	
	def carga_tipo_registro(self):
		param = self.parent.rucr.text().strip()
		rst = self.consultas().lista_tipo_registros((param,))
		
		combo= self.parent.combo_tipo_reg

		if not rst:
			combo.clear()
			combo.addItems(['--'])
			combo.setCurrentIndex(0)
			return

		lista_tipos,= list(zip(*rst))
		if combo.currentIndex() >= 0:
			return 
		combo.clear()
		combo.addItems(lista_tipos)
		combo.setCurrentIndex(-1)

	def valida_tab_adicionales(self):
		valor = self.parent.rucr.text().strip()
		rst = self.consultas().search_razon_social((valor,))
		frame_layout = self.parent.frame_28.layout()

		if rst:
			if rst[1] != 'NN': 
				self.parent.tabWidget.setTabEnabled(2, True)
				self.parent.variable_datos_adicionales = '01'
				frame_layout = self.parent.frame_21.layout()
		frame_layout.addWidget(self.parent.bt_guardar)

	def busca_tipo_registro(self):	
		param = self.parent.rucr.text().strip()
		rst = self.consultas().search_tipo_flete((param,))

		self.enabled_widgets(False)
		# ...............................
	
		self.parent.check_tn.setChecked(Qt.Checked)
		try:
			self.parent.origen.textChanged.disconnect(self.parent.valida_input)
			self.parent.destino.textChanged.disconnect(self.parent.valida_input)
			self.parent.autoCompletado_vacio()	
		except:
			pass
		# ...............................
		if not rst:
			self.parent.check_normal.setChecked(Qt.Checked)
			self.parent.check_normal.setEnabled(False)
			return

		if self.parent.check_normal.isChecked():
			return

		sinalerta(self, self.parent.origen)
		sinalerta(self, self.parent.destino)
	
		self.parent.origen.textChanged.connect(self.parent.valida_input)
		self.parent.destino.textChanged.connect(self.parent.valida_input)

		self.parent.autocompleta_rutas()	
		self.parent.check_tn.setChecked(Qt.Checked)
		self.parent.check_normal.setEnabled(True)
		self.enabled_widgets(True)

	def enabled_widgets(self, boleano):
		self.parent.sub_total.setReadOnly(boleano)
		self.parent.sub_total.setReadOnly(boleano)
		self.parent.total.setReadOnly(boleano)

	# ................................................
	# ................................................
	def busca_tipo_unidad(self):
		param = self.parent.acoplado.text()
		rst = self.consultas().search_tipo_unidad((param,))
		
		if self.parent.tipo.text().strip() == '-':
			self.parent.tipo.setText('')

		if not rst:
			return
		if self.parent.acoplado.text().strip() == 'NO APLICA':
			return
		self.parent.tipo.setText(str(rst[0]))
	 
	def busca_licencia_cond(self):
		param = self.parent.tracto.text()
		rst = self.consultas().search_licencia_conductor((param,))
		self.parent.licencia.setText('-')
		self.parent.conductor.setText('-')
		self.parent.tipo.setText('')
		self.parent.acoplado.setReadOnly(False)
 	
		if self.parent.acoplado.text() == 'NO APLICA':
			sinalerta(self, self.parent.acoplado)
			self.parent.acoplado.setText('')

		if not rst:
			if self.parent.acoplado.text() == 'NO APLICA':
				self.parent.acoplado.setText('')
			return

		self.parent.licencia.setText(str(rst[0]))
		self.parent.conductor.setText(str(rst[1]))

		# .................................
		if rst[2] in ['FURGON/PORTER', 'CAMIONETA', 'CAMION']:
			self.parent.acoplado.setText('NO APLICA')
			self.parent.acoplado.setReadOnly(True)
			self.parent.tipo.setText(" " + str(rst[2]))

	def buscar_precio_tonelada(self):
		if self.parent.check_tn.isChecked() == True:
			param = (self.parent.origen.text().strip(), self.parent.destino.text().strip(),
					 self.parent.rucr.text())
			rst = self.consultas().search_flete_tonelada(param)

			self.parent.cant.setReadOnly(True)
			self.parent.tonelada.setText('-')
			
			if not rst:
				return
			self.parent.cant.setReadOnly(False)
			self.parent.tonelada.setText(str(format(rst[0], '0,.4f')))

	def calculo_totales(self):
		if self.parent.check_tn.isChecked() == True:
			try:
				flete_tn = float(self.parent.cant.text()) * float(self.parent.tonelada.text())
			except:
				flete_tn = float('0.00')
			self.parent.sub_total.setText(str(flete_tn))
			formato_moneda_especial(self, self.parent.sub_total)

		try:
			estiba = float(self.parent.estiba.text().replace(',',''))
			desestiba = float(self.parent.desestiba.text().replace(',',''))
			falso_flete = float(self.parent.falso_flete.text().replace(',',''))
		except:
			estiba = float('0.00')
			desestiba = float('0.00')
			falso_flete = float('0.00')

		try:
			t_sub = float(self.parent.sub_total.text().replace(",",""))
		except:
			t_sub = float('0.00')
		total = (t_sub + estiba + desestiba + falso_flete)*1.18

		if self.parent.sub_total.text() != '':
			self.parent.total.setText(str(total))
			formato_moneda(self, self.parent.total)
			formato_moneda_especial(self, self.parent.sub_total)

	def calculo_por_total(self):
		try:
			texto_sub_total = self.parent.sub_total.text()
			texto_estiba = self.parent.estiba.text()
			texto_desestiba = self.parent.desestiba.text()
			texto_falsoflete = self.parent.falso_flete.text()

			if texto_sub_total == '':
				sub_total = 0
			else:
				sub_total = float(texto_sub_total.replace(',',''))

			if texto_estiba == '':
				estiba = 0
			else:
				estiba = float(texto_estiba.replace(',',''))

			if texto_desestiba == '':
				desestiba = 0
			else:
				desestiba = float(texto_desestiba.replace(',',''))

			if texto_falsoflete == '':
				falso_flete = 0
			else:
				falso_flete = float(texto_falsoflete.replace(',',''))

			total_extras = estiba + desestiba + falso_flete
			suma_comparacion = round((total_extras + sub_total)*1.18, 2)

			total = float(self.parent.total.text().replace(',',''))

			if total_extras == 0 or suma_comparacion != total:
				total_final = (total)/1.18 - total_extras
				self.parent.sub_total.setText(str(total_final))

			formato_moneda_especial(self, self.parent.sub_total)
			formato_moneda(self, self.parent.total)
		except:
			pass

	def update_form(self):
		if self.parent.check_normal.isChecked() == True:
			self.parent.cant.setVisible(False)
			self.parent.tonelada.setVisible(False)
			self.parent.label_tonelada.setVisible(True)

			self.parent.cant.setText('')
			self.parent.tonelada.setText('')
			self.parent.estiba.setText('0')
			self.parent.desestiba.setText('0')
			self.parent.falso_flete.setText('0')
			self.parent.sub_total.setReadOnly(False)
			self.parent.total.setReadOnly(False)
			# self.parent.sub_total.clear()
			# self.parent.total.clear()
			self.parent.cant.setReadOnly(True)

			sinalerta(self, self.parent.origen)
			sinalerta(self, self.parent.destino)

			try:
				self.parent.origen.textChanged.disconnect(self.parent.valida_input)
				self.parent.destino.textChanged.disconnect(self.parent.valida_input)
				self.parent.autoCompletado_vacio()	
			except:
				pass
		else:
			self.parent.cant.setVisible(True)
			self.parent.tonelada.setVisible(True)
			self.parent.label_tonelada.setVisible(False)

	# ....................................
	def actualizar_ruc_dest(self, event):
		if event == 2:
			self.parent.rucd.setReadOnly(False)
			self.parent.rucd.setText('')
			self.parent.razond.setText('')
			self.parent.rucd.setFocus()
		else:
			self.parent.rucd.setReadOnly(True)
			self.parent.rucd.setText('0')
			self.parent.razond.setText('NINGUNO')

	def cambiar_tracto(self, event):
		if event == 2:
			self.parent.cambio.setReadOnly(False)
			self.parent.cambio.setFocus()
			self.parent.cambio.setText('')
		else:
			self.parent.cambio.setText('NO')
			sinalerta(self, self.parent.cambio)
			self.parent.cambio.setReadOnly(True)

	# ...............................
	def provision_flete(self, event):
		if event == 2:
			secuencia, id_secuencia = correlativoMaster_periodo(self, 'provision', 'M')
			self.parent.lista_guias.append((
				'GUIA TRANSPORTISTA',	
				'PROV',
				str(id_secuencia).zfill(8)
			))
			nguia = 'PROV' + ' - ' + str(id_secuencia).zfill(8)

			self.parent.bt_guias.setEnabled(False)
			self.parent.label_gt.setText('1')
			self.parent.label_guia.setText(nguia)
			self.actualizar_provision(id_secuencia)
		else:
			self.parent.bt_guias.setEnabled(True)
			self.parent.lista_guias = []
			self.parent.label_gt.setText('0')

	def actualizar_provision(self, id_secuencia):
		updateCorrelativos_actualizado(self, int(id_secuencia)+1, 'provision')


	# genera boton para guardar segun validacion de adiciones .......
	def crear_boton(self):
		font = QFont()
		font.setFamily("calibri")
		font.setPointSize(8)
		size_policy = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
		
		tool_button = QToolButton(self.parent.frame_28)
		tool_button.setFont(font)
		tool_button.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
		tool_button.setAutoRaise(True)
		tool_button.setSizePolicy(size_policy)
		# tool_button.setFixedHeight(incremento)
		tool_button.setMaximumSize(400,1500)

		tool_button.setIcon(QIcon(':/icons/guardar'))
		tool_button.setText(' Guardar Registro')
		#tool_button.setStyleSheet("color: #2C3E50")
