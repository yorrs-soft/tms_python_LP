from PyQt5.QtGui import QPixmap, QIcon, QColor, QCursor
from PyQt5.QtCore import (Qt, QSize, QThread, QTimer, pyqtSignal, pyqtSlot, QObject,
							QPropertyAnimation)
from PyQt5.QtWidgets import (QAction, QMessageBox,  QTreeWidget, QSizePolicy)
							 
class MenuDesplegable():
	def __init__(self, parent=None):
		self.parent = parent

	#usuclave.setShortcut("Ctrl+D")
	def cargar_menu_desplegable(self):
		self.usuclave = QAction(QIcon('Imagenes/iconos/pasword.ico'),"Cambiar Password", self)
		# self.usuclave.triggered.connect(self.tipo_cambio)
		
		self.usuadd = QAction(QIcon('Imagenes/iconos/usuarios.ico'),"Agregar Usuario", self)
		# self.usuadd.triggered.connect(self.tipo_cambio)

		self.modiusu = QAction(QIcon('Imagenes/iconos/ediusers.ico'),"Edita / Elimina Usuario", self)
		# self.modiusu.triggered.connect(self.tipo_cambio)


		exitAction = QAction(QIcon(":/icons/menus"),"Flujo de Terceros",self)        
		# exitAction.triggered.connect(self.nuevoregistro)

		self.facturaventas = QAction(QIcon(":/icons/menus"),"Facturas - Ventas",self)
		self.facturaventas.setEnabled(False)
		# self.facturaventas.triggered.connect(self.ventana_ventas) 
		
		self.facturascompras = QAction(QIcon(":/icons/menus"),"Facturas - Compras",self)
		self.facturascompras.setEnabled(False)
		# self.facturascompras.triggered.connect(self.ventanaCompras) 
		
		self.factutrasterceros = QAction(QIcon(":/icons/menus"),"Facturas Terceros",self)
		self.factutrasterceros.setEnabled(False)
		# self.factutrasterceros.triggered.connect(self.factura_terceros) 
		
		self.ventas_t = QAction(QIcon(":/icons/menus"),"Totales Ventas Detallado",self)
		self.ventas_t.triggered.connect(self.ventana_totales_ventas) 
		self.ventas_t.setEnabled(False)
			

		# Menu Finanzas ............................................................................
		
		self.finanzasp = QAction(QIcon(":/icons/menus"),"Flujo Documentario",self)
		# self.finanzasp.triggered.connect(self.ventana_finanzas) 
		self.finanzasp.setEnabled(False)

		self.bancos = QAction(QIcon(":/icons/menus"),"Bancos",self)
		# self.bancos.triggered.connect(self.ventana_bancos) 
		self.bancos.setEnabled(False)
		
		self.reportefn = QAction(QIcon(":/icons/menus"),"Reportes Finanzas",self)
		self.reportefn.setEnabled(False)
		
			
		# ---------- MENU LOGISTICA -------------	
		self.cuadroMaster = QAction(QIcon(":/icons/menus"),"Master Fletes",self)
		# self.cuadroMaster.triggered.connect(self.ventanaCM)
		self.cuadroMaster.setEnabled(False)
		
		self.masterguias = QAction(QIcon(":/icons/menus"),"Master Guias",self)
		# self.masterguias.triggered.connect(self.ventanaGuias)
		self.masterguias.setEnabled(False)
		
		self.masterseries = QAction(QIcon(":/icons/menus"),"Control - Serie de Guias",self)
		# self.masterseries.triggered.connect(self.ventanaseries)
		self.masterseries.setEnabled(False)
		
		self.cotizaciones = QAction(QIcon(":/icons/menus"),"Lista de Cotizaciones",self)
		# self.cotizaciones.triggered.connect(self.ventana_cotizacion)
		
		self.servtercero = QAction(QIcon(":/icons/fleten"),"Solicitud - Servicio",self)
		# self.servtercero.triggered.connect(self.Solicitud_service)
		# self.servtercero.triggered.connect(self.prueba_pandas)
		
		
		# Herramientas ................................................................

		# self.pclientes = QAction(QIcon(":/icons/menus"), "Clientes - Proveedores",self)
		# self.pclientes.triggered.connect(self.ventanaprovee)

		self.placasunid = QAction(QIcon(":/icons/menus") ,"Lista de Unidades",self)
		# self.placasunid.triggered.connect(self.ventanaplacas)

		self.regconductores = QAction(QIcon(":/icons/menus") ,"Lista Conductores",self)
		self.regconductores.triggered.connect(self.ventanaconductores)
		
		self.rutaspdf = QAction(QIcon(":/icons/menus") ,"Rutas de PDF",self)
		
		self.tipoc = QAction(QIcon(":/icons/menus") ,"Tipo de Cambio",self)
		# self.tipoc.triggered.connect(self.ventanaTipoc)
		
		# Documentos .............................................................
		
		self.Ordenes_Clientes = QAction(QIcon(":/icons/menus"), "Ordenes Clientes",self)
		# self.Ordenes_Clientes.triggered.connect(self.ventana_orden_c)
		
		self.Ordenes_Terceros = QAction(QIcon(":/icons/menus"), "Ordenes Terceros",self)
		# self.Ordenes_Terceros.triggered.connect(self.ventana_orden_t)
		
		self.gen_detalle_liqui = QAction(QIcon(":/icons/menus"), "Generar Detalle Liquidacion",self)
		self.gen_coti = QAction(QIcon(":/icons/menus"), "Generar Cotizacion",self)
		self.ver_ordent = QAction(QIcon(":/icon s/menus"), "Buscar Orden",self)
		self.Genera_ordent = QAction(QIcon(":/icons/menus"), "pip installGenerar Orden",self)

		# Almacen ................................................................

		self.almacen_inventario = QAction(QIcon(":/icons/productos"), "Flujo de Almacen - Mantenimiento",self)
		self.almacen_inventario.setEnabled(False)
		self.almacen_inventario.triggered.connect(self.ventana_inventario)
			
		# self.almacen_ordenes = QAction(QIcon(":/icons/ordenAlmacen"), "Ordenes de Compra",self)
		# self.almacen_ordenes.setEnabled(True)
		# self.almacen_ordenes.triggered.connect(self.ventana_listaorden)

		self.param_almacen = QAction(QIcon(":/icons/ordenes"), "Parametros Almacen",self)
		self.param_almacen.setEnabled(True)
		# self.param_almacen.triggered.connect(self.ventana_listaorden)
		
		# ADMINISTRACION............................................................................

		self.mdashboard = QAction(QIcon(":/icons/menus") ,"DashBoard",self)
		self.mdashboard.setEnabled(False)
		self.newusers = QAction(QIcon(":/icons/addusu") ,"Nuevo Usuario",self)
		self.newusers.setEnabled(False)
		self.edit_password = QAction(QIcon(":/icons/editclave") ,"Cambiar Clave",self)
		self.edit_password.triggered.connect(self.ventana_password)


		menu = self.menuBar()
		# menuprog = menu.addMenu("&Facturación")
		# menuprog.addAction(self.facturaventas)
		# menuprog.addAction(self.facturascompras) 
		# menuprog.addAction(self.factutrasterceros)
		
		# menuprog.addAction(self.factutrasterceros)
		
		# menuprog.addAction(self.ventas_t)


		# menuprog = menu.addMenu("&Finanzas")
		# menuprog.addAction(self.bancos)
		# menuprog.addAction(self.finanzasp)
		# menuprog.addAction(self.reportefn)

		# menuprog = menu.addMenu("&Operaciones")
		# # menuprog.addAction(self.Master)
		# menuprog.addAction(self.cuadroMaster)
		# menuprog.addAction(self.masterguias)
		# menuprog.addAction(self.masterseries)


		menuprog = menu.addMenu("&Herramientas")
		# menuprog.addAction(self.placasunid)
		menuprog.addAction(self.regconductores)
		
		
		# menuprog = menu.addMenu("&Almacen")
		# menuprog.addAction(self.almacen_inventario)
		# menuprog.addAction(self.regconductores)

		menuprog = menu.addMenu("&Administración")
		menuprog.addAction(self.mdashboard)
		confUsuario = menuprog.addMenu("&Mant. Usuarios")
		confUsuario.addAction(self.newusers)
		confUsuario.addAction(self.edit_password)
		self.menu_confUsuario = confUsuario