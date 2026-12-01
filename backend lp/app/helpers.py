from datetime import datetime, date

def convertir_placa_formato_estandar(placa:str):
	"""" Placa sin guion Ejemplo: AXP739 """
	
	valor = placa
	# validar si existe Guion
	c_guion = True if valor.count('-') == 1 else False

	placa_formateada = valor
	if c_guion:
		sin_guion = valor.split('-')
		placa_formateada = f"{sin_guion[0]}{sin_guion[1]}"
	return placa_formateada

def convertir_placa_con_guion(placa:str):
	"""" Convertimos una placa simple al formato visual Ejemplo: AXP-739 """

	c_guion = True if placa.count('-') == 1 else False

	if c_guion:
		placa_normal = placa
	else:	
		placa_normal = f"{placa[:3]}-{placa[-3:]}"				
	return placa_normal


def search_empresa_por_index(index:str):
	empresas = {
            "1": "TRANSCARGO",
            "2": "LOTRANSA",
            "3": "TRANSLOGISTIC",
            "4": "PAUCAR INTER"
    	}
	dato = empresas.get(index, '-')
	return dato


def str_to_datetime(fecha:str):
	return datetime.strptime(fecha, '%Y-%m-%d')