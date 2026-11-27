from time import time, sleep
from PyQt5.QtWidgets import (QWidget, QToolButton)


class valoresBarraManager():
	_instance = None	

	def __new__(cls):
		if cls._instance is None:
			cls._instance = super().__new__(cls)
			cls._instance.barra_estado = None
		return cls._instance
	
	def set_barra_estado(self, barra_estado):
		self.barra_estado = barra_estado
		
	def get_barra_estado(self):
		return self.barra_estado		

class SharedData:
	_instance = None

	def __new__(cls):
		if cls._instance is None:
			cls._instance = super().__new__(cls)
			cls._instance.param_filtro = None
		return cls._instance

class SharedDataAdicional:
	_instance = None
	def __new__(cls):
		if cls._instance is None:
			cls._instance = super().__new__(cls)
			cls._instance.param_filtro_adicional = None
		return cls._instance

class VariableSubMenu:
	_instance = None
	def __new__(cls):
		if cls._instance is None:
			cls._instance = super().__new__(cls)
			cls._instance.variable_sub_menu = '0'
		return cls._instance

class ParamExtras:
	_instance = None

	def __new__(cls):
		if cls._instance is None:
			cls._instance = super().__new__(cls)
			cls._instance.param_extras = None
		return cls._instance

class SingletonMainWindow: 
    _instance = None
    
    @classmethod
    def get_instance(cls):
        return cls._instance 

    @classmethod
    def create_instance(cls, main_window):
        if cls._instance is None:
            cls._instance = main_window

    @classmethod
    def reset_instance(cls):
        cls._instance = None
	
class opcionesBarraEstado():
	def __init__(self, parent=None, valor='1'):
		self.barra_estado = valoresBarraManager()
		self.variable_filtro = SharedData()
		self.variable_filtro_adicional = SharedDataAdicional()
		self.lista_valores = self.lista_valores_barra()
		self.mainParent = SingletonMainWindow().get_instance()
		self.variable_extras = ParamExtras()

		self.eliminar_sub_menu_button(valor)
	
	def asignar_modal_to_principal(self, ventana_modal):
		if self.mainParent is not None:
			self.mainParent.dialogos_abiertos.append(ventana_modal) 

	# -- ya no se usara mas eliminar al terminar refactorizacion total .................
	# ..................................................................................
	def calculo_total_registros(self, cantidad, total=0, total_2=0):
		for x in self.lista_valores[1]:
			if x.objectName() == 'total_registros':
				x.setText(str(cantidad))
			if x.objectName() == 'label_montos':
				total = format(total, '0,.2f')
				x.setText('S/ ' + str(total))
			if x.objectName() == 'label_montos_usd':
				total = format(total_2, '0,.2f')
				x.setText('$ ' + str(total))


	def get_lista_permisos(self):
		if self.mainParent is not None:
			return self.mainParent.lista_permisos 
		
		return []


	# -- ya no se usara mas eliminar al terminar refactorizacion total .................
	def asigna_variable_sub_menu(self, valor):
		self.variable_submenu.variable_sub_menu = valor

	# -- ya no se usara mas eliminar al terminar refactorizacion total .................
	def asigna_valor_modulo(self , modulo_active):
		for x in self.lista_valores[1]:
			if x.objectName() == 'ref_modulo':
				x.setText(str(modulo_active))

	# -- ya no se usara mas eliminar al terminar refactorizacion total .................
	def reasignar_valor_modulo(self, valor_modulo:str):
		self.mainParent.ref_modulo.setText(str(valor_modulo))

	# -- ya no se usara mas eliminar al terminar refactorizacion total .................
	def asigna_valores_param(self, param, modulo=''):
		self.variable_filtro.param_filtro = param

	# -- ya no se usara mas eliminar al terminar refactorizacion total .................
	def asigna_valores_param_adicional(self, param):
		self.variable_filtro_adicional.param_filtro_adicional = param

	# -- ya no se usara mas eliminar al terminar refactorizacion total .................
	def activa_reportes(self, boleano):
		self.mainParent.barra_t.bt_mov_detallado.setEnabled(boleano)

	# -- ya no se usara mas eliminar al terminar refactorizacion total .................
	def get_bt_exportar(self):
		for x in self.lista_valores[0]:
			if x.objectName() == 'bt_mov_detallado':
				return x

	# -- ya no se usara mas eliminar al terminar refactorizacion total .................
	def get_valor_modulo(self):
		modulo = self.mainParent.ref_modulo.text().strip()
		if modulo != "":
			return modulo
		return ''

		# modulo = ''
		# for x in self.lista_valores[1]:
		# 	if x.objectName() == 'ref_modulo':
		# 		modulo  = x.text().strip()
		# return modulo

	# -- ya no se usara mas eliminar al terminar refactorizacion total .................
	def get_param_extras(self):
		return self.variable_extras.param_extras
			
	# -- ya no se usara mas eliminar al terminar refactorizacion total .................
	# ..................................................
	def update_valores(self, cantidad=None, modulo=None, boleano=None, param=None):
		# self.calculo_total_registros(cantidad)
		self.asigna_valor_modulo(modulo)
		if param is not None:
			self.asigna_valores_param(param)
		self.activa_reportes(boleano)

	# -- ya no se usara mas eliminar al terminar refactorizacion total .................
	def update_valores_extras(self, param_extras):
		self.variable_extras.param_extras = param_extras
	
	# -- ya no se usara mas eliminar al terminar refactorizacion total .................
	def reinicia_valores(self):
		self.calculo_total_registros('0', 0)
		self.activa_reportes(False)

	# -- ya no se usara mas eliminar al terminar refactorizacion total .................
	# ..................................................
	def suma_tabla(self, columna):
		lsuma = []
		vsuma = '0'
		for x in range(0, self.tabla.rowCount()):
			valor = float(self.tabla.item(x, columna).text().strip().replace(',',''))
			lsuma.append(valor)
		vsuma = sum(lsuma) 
		return vsuma
	
	# -- ya no se usara mas eliminar al terminar refactorizacion total .................		
	def lista_valores_barra(self):
		name_frame = self.barra_estado.get_barra_estado()
		lista_labels = ['total_registros', 'ref_modulo', 'label_montos']
		llabels= []
		for x in name_frame.findChildren(QWidget):
			if x.objectName() in lista_labels:
				llabels.append(x)
		lista_btns = []
		return lista_btns, llabels


	# ASIGNACION DE SUB MENU - BOTONES SEGUN MODULO ACTUAL .................
	# .....................................................................
	# -- ya no se usara mas eliminar al terminar refactorizacion total .................		

	def name_boton_report(self):
		barra_toolbar = self.mainParent.barra_t
		boton = barra_toolbar.bt_mov_detallado
		return boton

	# -- ya no se usara mas eliminar al terminar refactorizacion total .................		
	def asignar_sub_menu_button(self, sub_menu, param_adicional):
		boton = self.name_boton_report()
		
		boton.setMenu(sub_menu.get_menu_button())
		boton.setPopupMode(QToolButton.MenuButtonPopup)
		try:
			boton.clicked.disconnect()
		except TypeError:
			pass  
		# param adiciOnal = SINP , CONP
		if param_adicional == 'CONP':
			self.asignar_parametro_adicional()		

	# -- ya no se usara mas eliminar al terminar refactorizacion total .................		
	def asignar_parametro_adicional(self):
		# Parametros de modulo actual 
		data = self.variable_filtro.param_filtro
		
		# Parametros de filtro - Guias por Cobrar
		values = {
			'mf.fechac between': data['fv.fecha between'],
			'mf.empresa': data['fv.empresa'],
			'clientes.razonsocial': data['clientes.razonsocial'],
			'gcorrel' : data['fv.nfactura'],
		}
		self.asigna_valores_param_adicional(values)

	def funcion_especial_sub_menu(self, valor_modulo):
		self.reasignar_valor_modulo(valor_modulo)
		self.mainParent.exportar_tabla_por_filtro()

	def eliminar_sub_menu_button(self, valor:str):
		if valor == "0":
			boton = self.name_boton_report()	
			# desconectamos cualquier señal :
			try:
				boton.clicked.disconnect()
			except TypeError:
				pass  

			boton.setMenu(None)
			boton.setPopupMode(QToolButton.InstantPopup)
			boton.clicked.connect(self.mainParent.exportar_tabla_por_filtro)
		

	
		

	# Modelo de creacion de sub menu para logica nueva .... 
	
	# def obtener_menu_exportacion(self):
	# 	# Usamos tu misma clase constructora de menús
	# 	menu = MenuContextualTablas(self)
	# 	# El lambda llama directamente a la función de ESTE módulo, pasando el tipo
	# 	menu.createItemMenu(['report3', 'Reporte Simplificado'], 
	# 						lambda: self.generar_excel('simplificado'))
							
	# 	menu.createItemMenu(['report1', 'Reporte Detallado'], 
	# 						lambda: self.generar_excel('detallado'))
							
	# 	menu.createItemMenu(['mas_detalle', 'Reporte Finanzas'], 
	# 						lambda: self.generar_excel('finanzas'))
							
	# 	return menu.get_menu_button() # Asumiendo que esto devuelve el QMenu real

	
		