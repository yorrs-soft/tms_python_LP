from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon

from generales.funcionesGenerales import search_index_combo
from ..registros.nuevo_flete import uiMainRegistros

class EdicionFlete():
	def __init__(self,  parent):
		self.parent = parent

		# self.rst = resultado
		self.consultas = parent.consultas
		self.tabla = parent.tabla

		self.iniciar_formulario()

	def iniciar_formulario(self):
		self.ventana_edicion = uiMainRegistros('ED', self.parent)
		self.ventana_edicion.setWindowModality(Qt.ApplicationModal)
		self.carga_datos_edicion(self.ventana_edicion)
		self.ventana_edicion.show()

	def carga_datos_edicion(self, ventana):
		param = self.parent.getCampo(0)
		rst = self.consultas().datos_para_edicion((param,))

		if not rst:
			return

		ventana.combo_empresa.currentIndexChanged.disconnect(ventana.validate_guide_window)
		ventana.rucr.setText(str(rst[0][2]))
		ventana.proceso.buscar_razon_social(1)
		ventana.proceso.carga_tipo_registro()

		estiba = 0
		desestiba = 0
		falso_flete = 0

		for x in rst:
			estiba, desestiba, falso_flete = [x[15], x[16], x[17] ]
			search_index_combo(self, ventana.combo_empresa, x[0])
			search_index_combo(self, ventana.combo_moneda, x[22])
			ventana.fecha.setDate(x[1])
			ventana.rucd.setText(str(int(x[3])))
			ventana.tracto.setText(str(x[4]))
			ventana.acoplado.setText(str(x[5]))
			ventana.cambio.setText(str(x[6]))
			ventana.licencia.setText(str(x[7]))
			ventana.conductor.setText(str(x[8]))
			ventana.lreemplazo.setText(str(x[9]))
			ventana.reemplazo.setText(str(x[10]))
			
			ventana.mfactura.setText(str(x[23]))
			ventana.detalle.setText(str(x[11]))
			ventana.origen.setText(str(x[12]))
			ventana.destino.setText(str(x[13]))
			search_index_combo(self, ventana.combo_tipo_reg, x[21])
			
		ventana.proceso.buscar_razon_social(2)
		ventana.proceso.busca_tipo_unidad()

		ventana.tabWidget.tabBarClicked.disconnect(ventana.hoja_adicionales)
		ventana.tabWidget.currentChanged.disconnect(ventana.hoja_adicionales)

		if rst[0][18]:
			ventana.cant.setText(str(rst[0][19]))
			ventana.proceso.buscar_precio_tonelada()
		else:
			ventana.check_normal.setChecked(Qt.Checked)
			ventana.sub_total.setText(str(rst[0][14]))

		# -- agregamos campos despues de busqueda razon social (quimpac, machu, etc ) buscan por tn y reiniciar valores ....
		ventana.estiba.setText(str(estiba))
		ventana.desestiba.setText(str(desestiba))
		ventana.falso_flete.setText(str(falso_flete))

		ventana.proceso.calculo_totales()
		ventana.check_prov.setEnabled(False)

		self.personalizar_ventana(ventana)
		self.lista_edicion_guias(ventana)
		self.save_array(ventana)

	def lista_edicion_guias(self, ventana):
		param = self.parent.getCampo(0)
		rst = self.consultas().lista_guias_asociadas((param,))
		if not rst:
			return 
				
		for x in rst:
			ventana.lista_guias.append((
				x[0], x[1], x[2]
			))

	def save_array(self, ventana):
		count_gr = 0
		count_gt = 0
		for x in ventana.lista_guias:
			if x[0] == 'GUIA REMITENTE':
				count_gr +=1
			if x[0] == 'GUIA TRANSPORTISTA':
				count_gt += 1

		ventana.label_gt.setText(str(count_gt))
		ventana.label_gr.setText(str(count_gr))

	def personalizar_ventana(self, ventana):
		ventana.bt_guias.setIcon(QIcon(':/icons/editaguias'))
		ventana.bt_guardar.setIcon(QIcon(':/icons/guardaredit'))
		
		ventana.bt_guias.setText(' Editar Guias')
		ventana.bt_guardar.setText(' Actualizar Registro')
		ventana.bt_guardar.clicked.disconnect(ventana.guardar_registro)
		ventana.bt_guardar.clicked.connect(ventana.actualizar_registro)
		try:
			pass
		except:
			pass
			
