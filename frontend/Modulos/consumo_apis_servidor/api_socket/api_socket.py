import os
import requests
import socketio
import time
from PyQt5.QtWidgets import (QMessageBox)

X_API_KEY="API_KEY_6065576048&2330699339:045055697"

class SocketServer :
	# _instance = None

	# def __new__(cls, parent=None):
	# 	if cls._instance is None:
	# 		cls._instance = super(SocketServer, cls).__new__(cls)
	# 		cls._instance._initialized = False
	# 	return cls._instance

	def __init__(self, parent=None):
		# if self._initialized:
		# 	return
		# self._initialized = True

		self.path_socket = os.getenv("PATH_SOCKET")

		self.parent = parent
		self.sio = socketio.Client()
		self.connected = False
		self._register_events()


	def _register_events(self):
		@self.sio.event
		def connect():		
			print("✅ Conectado al servidor")
			self.connected = True

		@self.sio.event
		def connect_error(data):
			print("❌ Error de conexión:", data)

		@self.sio.on("respuesta")
		def on_respuesta(data):
			print("📩 Respuesta del servidor:", data)


		@self.sio.on("respuesta_confirmacion_eliminacion")
		def on_confirmacion(data):
		    print("🔁 Frontend informó que el gasto ya estaba eliminado:", data)

	def connect(self):
		if not self.connected:
			try:
				self.sio.connect(
					self.path_socket, 
					auth={
						"apiKey": X_API_KEY
					}
				)
			except Exception as e:
				print("❌ No se pudo conectar a la API del servidor:", str(e))


	def send_event(self, event, data):
		if self.connected:
			self.sio.emit(event, data)
		else:
			QMessageBox.warning(self.parent, 'Advertencia',"No está conectado al servidor. Evento no enviado. ⚠️" )
		

	def disconnect(self):
	    if self.connected:
	        self.sio.disconnect()



























# cuando se ejecuta a traves de http (post o get) 
# headers = {
#     "User-Agent": "Mozilla/5.0 (Win ows NT 10.0; Win64; x64) AppleWebKit/537.36 "
#                   "(KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
#     "Accept": "application/json", 
#     'X-API-KEY' : 'api-key-probando'
# }
# response = requests.post("http://127.0.0.1:4000/gasto_eliminado", json=data, headers=headers)
# print(response)