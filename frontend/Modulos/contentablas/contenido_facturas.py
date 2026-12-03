
from Modulos.facturacion.facturas.facturas_dto import FacturaDTO, ViajesPendientesFacturaDTO
from Modulos.finanzas.finanzas_dto import FacturasPendientesDTO, FinanzasDTO
from PyQt5.QtCore import (Qt)

from generales.colores_app import ColoresApp
from generales.funcionesGenerales import (setitemTabla)

class ContenidoFacturacion():
	def __init__(self):
		self.colores = ColoresApp()
		self.empresa_colores = self.colores.get_empresa_colores()

	def tabla_facturas_ventas(self, tabla, rst, referencia):
		fila = referencia
		for x in rst:
			x:FacturaDTO = x

			tabla.insertRow(fila)
			tabla.setItem(fila, 0, setitemTabla(self, 'colum', x.id_factura, 'C', colorB=self.colores.color_asientos, data_obj=x))
			tabla.setItem(fila, 1, setitemTabla(self, 'colum', x.fecha_formateada , 'C'))
			tabla.setItem(fila, 2, setitemTabla(self, 'colum', x.numero_factura , 'C'))
			tabla.setItem(fila, 3, setitemTabla(self, 'colum', ' ' + str(x.razon_social) , 'I'))
			tabla.setItem(fila, 4, setitemTabla(self, 'colum', x.monto_visual, 'D', colorF=self.colores.color_azul_monto))
			tabla.setItem(fila, 5, setitemTabla(self, 'colum', x.detraccion, 'C'))
			tabla.setItem(fila, 6, setitemTabla(self, 'colum', x.status_cobrado, 'C'))
			tabla.item(fila,0).setFlags(Qt.ItemIsEnabled)
			tabla.item(fila,4).setFlags(Qt.ItemIsEnabled)
			tabla.item(fila,5).setFlags(Qt.ItemIsEnabled)
			fila +=1
		tabla.resizeRowsToContents()


	def tabla_viajes_pendientes(self, tabla, rst, referencia):
		fila = referencia
		for x in rst:
			x:ViajesPendientesFacturaDTO = x

			tabla.insertRow(fila)
			tabla.setItem(fila, 0, setitemTabla(self, 'colum', str(x.codigo_viaje), 'C', colorB=self.colores.color_floral, data_obj=x))
			tabla.setItem(fila, 1, setitemTabla(self, 'colum', x.guias , 'C'))
			tabla.setItem(fila, 2, setitemTabla(self, 'colum', x.get_monto_visual , 'D'))			
			tabla.item(fila,0).setCheckState(Qt.Unchecked)
			tabla.item(fila,0).setFlags(Qt.ItemIsEnabled)

			fila +=1
		tabla.resizeRowsToContents()

	
	def tabla_registro_movimientos(self, tabla, rst, referencia):
		fila = referencia
		for x in rst:
			color_descuentos = self.colores.color_rojo_200 if float(x['otros_descuentos']) < 0 else self.colores.color_letra

			tabla.insertRow(fila)
			tabla.setItem(fila, 0, setitemTabla(self, 'colum', str(x['numero_factura']), 'C'))
			tabla.setItem(fila, 1, setitemTabla(self, 'colum', format(float(x['total_cobrado']), '0,.2f') , 'D')) #ojo aca es total cobrado
			tabla.setItem(fila, 2, setitemTabla(self, 'colum', format(float(x['total_detraccion']), '0,.2f') , 'D', colorF=self.colores.color_rojo_200))
			tabla.setItem(fila, 3, setitemTabla(self, 'colum', format(float(x['otros_descuentos']), '0,.2f') , 'D', colorF=color_descuentos))
			tabla.setItem(fila, 4, setitemTabla(self, 'colum', str(x['detalle']), 'C'))
			tabla.setItem(fila, 5, setitemTabla(self, 'colum', str(x['total_neto']), 'D'))
			fila +=1
		tabla.resizeRowsToContents()

	
	def tabla_finanzas_cuentas_por_cobrar(self, tabla, rst, referencia):
		fila = referencia
		for x in rst:
			x:FinanzasDTO= x

			tabla.insertRow(fila)
			tabla.setItem(fila, 0, setitemTabla(self, 'colum', x.numero_factura, 'C', colorB=self.colores.color_asientos, data_obj=x))
			tabla.setItem(fila, 1, setitemTabla(self, 'colum', x.fecha_formateada_emision , 'C'))
			tabla.setItem(fila, 2, setitemTabla(self, 'colum', x.fecha_formateada_vcto , 'C'))
			tabla.setItem(fila, 3, setitemTabla(self, 'colum', ' ' + x.razon_social , 'I'))
			tabla.setItem(fila, 4, setitemTabla(self, 'colum', x.total_factura_visual , 'D'))
			tabla.setItem(fila, 5, setitemTabla(self, 'colum', x.total_cobrado_visual , 'D'))
			tabla.setItem(fila, 6, setitemTabla(self, 'colum', x.total_saldo_visual , 'D'))
			tabla.setItem(fila, 7, setitemTabla(self, 'colum', x.status_factura, 'C'))
			tabla.setItem(fila, 8, setitemTabla(self, 'colum', x.dias_vcto, 'C'))
			tabla.item(fila,0).setFlags(Qt.ItemIsEnabled)
			# tabla.item(fila,4).setFlags(Qt.ItemIsEnabled)
			# tabla.item(fila,5).setFlags(Qt.ItemIsEnabled)
			fila +=1
		tabla.resizeRowsToContents()

		

	def tabla_lista_facturas_cobrar(self, tabla, rst, referencia):
		fila = referencia
		tabla.blockSignals(True) 
		try:
			for x in rst:
				x:FacturasPendientesDTO = x
				tabla.insertRow(fila)
				tabla.setItem(fila, 0, setitemTabla(self, 'colum', x.numero_factura, 'C', data_obj=x))
				tabla.setItem(fila, 1, setitemTabla(self, 'colum', '', 'C'))
				tabla.setItem(fila, 2, setitemTabla(self, 'colum', x.total_saldo_visual , 'C'))
				tabla.setItem(fila, 3, setitemTabla(self, 'colum', str(x.detraccion) , 'C'))
				tabla.setItem(fila, 4, setitemTabla(self, 'colum', '0.00', 'D'))
				tabla.setItem(fila, 5, setitemTabla(self, 'colum', '0.00', 'D'))
				tabla.setItem(fila, 6, setitemTabla(self, 'colum', '0.00', 'D'))
				
				tabla.item(fila, 0).setCheckState(Qt.Unchecked)
				tabla.item(fila, 1).setFlags(Qt.ItemIsEnabled | Qt.ItemIsEditable)
				tabla.item(fila, 2).setFlags(Qt.ItemIsEnabled | Qt.ItemIsEditable)
				tabla.item(fila, 5).setFlags(Qt.ItemIsEnabled | Qt.ItemIsEditable)
				
				fila +=1
		finally:
			tabla.blockSignals(False) 
		tabla.resizeRowsToContents()
