import sys
import os

def resolver_ruta(ruta_relativa):
	if hasattr(sys, '_MEIPASS'):
		return str(os.path.join(sys._MEIPASS, ruta_relativa))	
	else:
		return str(os.path.join(os.path.abspath('.'), ruta_relativa))

			

def set_medidas_frame_principal(self, parent):
	posx = parent.x()
	posy = parent.y()

	tama_x = parent.size().width()-315
	self.move(posx+tama_x, posy+83)


