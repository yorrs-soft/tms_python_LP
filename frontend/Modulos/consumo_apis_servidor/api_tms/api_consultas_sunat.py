import base64
import os
from pathlib import Path
import requests

from Modulos.Herramientas.carga_files.factory_file import factoryFile
from ..config import PATH_RED_LOCAL, PATH_RUTA_INTERNA_DOWLOAND
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
	
# -- SERVICIO PARA CONSULTAR A SUNAT APISISGEP ...

class ApiConsultasSunat:
	def __init__(self, numero_guia:str, parent) -> None:
		self.base_url = f"{PATH_RED_LOCAL}/guias" 
		self.param_file = factoryFile('','', parent)
		self.numero_guia = numero_guia 

		self.base64_str = ''
		self.path_guias_sunat = "//SERVER-DELL/File Pdf/OPERACIONES/GUIAS_ELECTRONICAS_SUNAT"

	def procesar_pdf_sunat(self):
		response = self.descargar_pdf_sunat()

		# -- convertimos a formato pdf --
		data_base64 = response.get('data') 
		self.base64_str = data_base64

		return {"success": True, "message": 'Guia descargada correctamente',}

	def descargar_pdf_sunat(self):
		nombre_archivo = self.numero_guia
	
		url = f"{self.base_url}/consultar-guia/{nombre_archivo}/pdf"
		response = requests.get(url=url) 

		status_code = response.status_code

		if status_code == 200:
			data = response.json()
			return data
		elif status_code == 401:
			raise ValueError("401 - No autorizado:\nVerifique sus credenciales de SUNAT.")
		elif status_code == 404:
			raise ValueError("La guía no existe en el sistema de SUNAT.")
		elif status_code == 422:
			raise ValueError("422 - Acceso denegado:\n* La guia no existe en el sistema de sunat\n* No puedes ver el detalle de esta Guia.")
		else:
			print(response.json().get('detail'))
			raise ValueError(f"Error al descargar PDF\n{response.json().get('detail')}")
	
	def mostrar_archivo_generado(self, datos=None):
		""""Solo recibe el archivo base 64 de api sunat y lo procesamos , 
		No se guarda en el disco del servidor"""
		
		pdf_decode = base64.b64decode(self.base64_str)

		ruta_path = rtv(PATH_RUTA_INTERNA_DOWLOAND)
		nombre_file = f"{self.numero_guia[:-5]}.pdf"
		file_path = os.path.join(ruta_path, nombre_file)

		# -- Guardamos en la ruta dowloands del programa para descarga lateral ...
		try:
			with open(file_path, 'wb') as f:
				f.write(pdf_decode)

		except Exception as e:
			print(e)
		
		self.param_file.reasignar_rutas([ruta_path, nombre_file])
		self.param_file.mostrar_solo_ventana_descargas(ruta_path, nombre_file)	
		# self.param_file.mostrar_file_pdf_flotante('GUIA-E-TRANSPORT')		
		
	def mostrar_archivo_generado_local(self, datos=None):
		pdf_decode = base64.b64decode(self.base64_str)

		ruta_path = rtv(PATH_RUTA_INTERNA_DOWLOAND)
		nombre_file = f"{self.numero_guia[:-5]}.pdf"
		file_path = os.path.join(ruta_path, nombre_file)

		# -- Guardamos en la ruta dowloands del programa para descarga lateral ...
		with open(file_path, 'wb') as f:
			f.write(pdf_decode)


		# -- GUARDADO LOCALMENTE DESDE FRONTED --------------------------------
		periodo = self.numero_guia[-4:]
		ruta_guias_sunat = os.path.join(f"{self.path_guias_sunat}/{periodo}", nombre_file)
		with open(ruta_guias_sunat, 'wb') as f:
			f.write(pdf_decode)
		# ----------------------------------------------------------------------


		self.param_file.reasignar_rutas([ruta_path, nombre_file])
		self.param_file.mostrar_solo_ventana_descargas(ruta_path, nombre_file)	
		# self.param_file.mostrar_file_pdf_flotante('GUIA-E-TRANSPORT')	
