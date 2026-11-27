import xlsxwriter
import os
from PyQt5.QtWidgets import QMessageBox
from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv
import time

# --- FACTORY OPTIMIZADA CON XLSXWRITER ---
class MyExcelReportFactory:
    def __init__(self, titulo, array_anchos, scalas, diseño, parent=None):
        self.parent = parent
        self.titulo = str(titulo)
        self.array_anchos = array_anchos
        self.scalas = scalas # [scale, left, right, top, bottom, footer, header]
        self.diseño = str(diseño)
        self.filepath = ""
        self.workbook = None
        self.worksheet = None

    def iniciar_libro(self, ruta_guardado):
        # Aseguramos que el directorio exista
        os.makedirs(rtv(ruta_guardado), exist_ok=True)
        self.filepath = os.path.join(rtv(ruta_guardado), f"{self.titulo}.xlsx")
        
        # Opcion: 'constant_memory': True ayuda si son millones de filas, 
        # pero impide escribir cabeceras después de los datos. 
        # XlsxWriter estandar ya es muy eficiente, lo usaremos normal.
        self.workbook = xlsxwriter.Workbook(self.filepath)
        self.worksheet = self.workbook.add_worksheet('Generate_Report')
        
        # Configuración inicial
        self.worksheet.hide_gridlines(2) # 2 = Ocultar
        self.worksheet.set_tab_color('#1072BA')
        
        # Definir formatos (ESTILOS) una sola vez para ahorrar memoria
        self._definir_estilos()
        self._configurar_pagina()
        self._ancho_columnas()

    def _definir_estilos(self):
        # Base borders
        border_settings = {'border': 1, 'border_color': '#808080'} # Thin gray
        
        # --- Estilos Base ---
        self.fmt_titulo = self.workbook.add_format({
            'bold': True, 'font_name': 'Calibri', 'font_size': 12,
            'align': 'left', 'valign': 'vcenter', 'indent': 1,
            'bottom': 1, 'bottom_color': '#808080'
        })
        
        # Cabeceras de tabla
        self.fmt_header = self.workbook.add_format({
            'bold': True, 'font_name': 'Calibri', 'font_size': 8,
            'align': 'center', 'valign': 'vcenter',
            'bg_color': '#BDD7EE', **border_settings
        })
        self.fmt_header_green = self.workbook.add_format({
            'bg_color': '#00B050', **border_settings
        })
        self.fmt_header_blue = self.workbook.add_format({
            'bold': True, 'font_name': 'Calibri', 'font_size': 8, 'font_color': 'white',
            'align': 'center', 'valign': 'vcenter',
            'bg_color': '#0070C0', **border_settings
        })

        # --- Estilos de Datos (Cuerpo) ---
        base_data = {'font_name': 'Calibri', 'font_size': 8, 'valign': 'vcenter', **border_settings}
        
        # Alineaciones
        self.fmt_left = self.workbook.add_format({**base_data, 'align': 'left', 'indent': 1})
        self.fmt_center = self.workbook.add_format({**base_data, 'align': 'center', 'text_wrap': True})
        self.fmt_right = self.workbook.add_format({**base_data, 'align': 'right', 'indent': 1})
        
        # Numeros y Fechas
        self.fmt_date = self.workbook.add_format({**base_data, 'align': 'center', 'num_format': 'dd-mm-yyyy;@'})
        self.fmt_number = self.workbook.add_format({**base_data, 'align': 'right', 'num_format': '#,##0.00'})
        
        # --- Estilos Condicionales (Texto Color) ---
        # Rojo (Pendiente)
        self.fmt_txt_rojo = self.workbook.add_format({**base_data, 'font_color': '#FF2121', 'align': 'left', 'indent': 1})
        # Azul (Sin Factura)
        self.fmt_txt_azul = self.workbook.add_format({**base_data, 'font_color': '#0070C0', 'align': 'left', 'indent': 1}) # Ajusté alineación según col 2
        # Morado (Anulada)
        self.fmt_txt_morado = self.workbook.add_format({**base_data, 'font_color': '#7030A0', 'align': 'left', 'indent': 1})

        # --- Estilos Condicionales (Fondo Color) ---
        # Amarillo (Lotransa)
        self.fmt_bg_amarillo = self.workbook.add_format({**base_data, 'bg_color': '#FFFF8F', 'align': 'left', 'indent': 1})
        # Celeste (Translogistic)
        self.fmt_bg_celeste = self.workbook.add_format({**base_data, 'bg_color': '#B7DEE8', 'align': 'left', 'indent': 1})
        # Verde (Paucar Inter)
        self.fmt_bg_verde = self.workbook.add_format({**base_data, 'bg_color': '#BCE292', 'align': 'left', 'indent': 1})

        # --- Estilos Totales (Resumen arriba) ---
        self.fmt_resumen_label = self.workbook.add_format({
            'bold': True, 'font_name': 'Calibri', 'font_size': 8, 'align': 'right', 'indent': 1
        })
        self.fmt_resumen_val = self.workbook.add_format({
            'bold': True, 'font_name': 'Courier New', 'font_size': 8, 
            'align': 'right', 'num_format': '#,##0.00', 'font_color': '#F2F2F2'
        })
        # Fondos para resumen
        self.bg_black = self.workbook.add_format({'bg_color': '#000000'}) # Solo fondo para mezclar propiedades si fuera necesario, pero mejor crear completo
        self.fmt_resumen_val_black = self.workbook.add_format({
             'bold': True, 'font_name': 'Courier New', 'font_size': 8, 
             'align': 'right', 'num_format': '#,##0.00', 'font_color': '#F2F2F2', 'bg_color': '#000000'
        })
        self.fmt_resumen_val_green = self.workbook.add_format({
             'bold': True, 'font_name': 'Courier New', 'font_size': 8, 'font_color': 'black',
             'align': 'right', 'num_format': '#,##0.00', 'bg_color': '#00B050'
        })
        self.fmt_resumen_val_blue = self.workbook.add_format({
             'bold': True, 'font_name': 'Courier New', 'font_size': 8, 
             'align': 'right', 'num_format': '#,##0.00', 'font_color': '#F2F2F2', 'bg_color': '#0070C0'
        })


    def _ancho_columnas(self):
        for idx, ancho in enumerate(self.array_anchos):
            self.worksheet.set_column(idx, idx, float(ancho))

    def _configurar_pagina(self):
        self.worksheet.set_paper(9) # A4
        if self.diseño != '0':
            self.worksheet.set_landscape()
        
        # Márgenes [left, right, top, bottom]
        self.worksheet.set_margins(
            left=float(self.scalas[1]), right=float(self.scalas[2]),
            top=float(self.scalas[3]), bottom=float(self.scalas[4])
        )
        self.worksheet.set_header(f"&R&P", {'margin': float(self.scalas[6])})
        self.worksheet.set_footer("", {'margin': float(self.scalas[5])})
        self.worksheet.set_print_scale(int(self.scalas[0] * 100)) # XlsxWriter usa porcentaje entero (ej 35)

    def cerrar_libro(self):
        try:
            self.workbook.close()
            return True, self.titulo
        except Exception as e:
            print(f"Error guardando: {e}")
            return False, ''


# --- CLASE REPORTE ---
class reportTablaMasterGuiasSimplificado:
    def __init__(self, rst_detalle, barra, parent=None):
        self.rst_detalle = rst_detalle
        self.parent = parent
        self.barra = barra

    def crea_reporte(self):
        ini = time.time()
        array_anchos = [12, 12, 10, 11, 30, 16, 26, 25, 25, 18, 23, 8, 12.5, 12.5, 12.5, 12.5, 12.5]
        # scalas: scale, left, right, top, bottom, footer, header
        lista_print = [0.35, 0.30, 0.30, 0.35, 0.35, 0.32, 0.32] 
        
        factory = MyExcelReportFactory('MASTER GUIAS SIMPLIFICADO - Report. General', array_anchos, lista_print, '1', self.parent)
        factory.iniciar_libro('file_reports/list_downloads/')
        
        wb = factory.workbook
        ws = factory.worksheet

        # 1. TITULO PRINCIPAL (Fila 1 a 3 -> Indices 0 a 2)
        # Merge range: A1:D3 -> (0,0) a (2,3)
        ws.merge_range(0, 0, 2, 3, 'REPORTE GENERAL MASTER - GUIAS SIMPLIFICADO  :', factory.fmt_titulo)
        
        # Altura de filas (Indices 0, 1, 2, 3, 4)
        ws.set_row(1, 18)
        ws.set_row(2, 18)
        ws.set_row(3, 18)
        ws.set_row(4, 28) # Fila 5 (Cabecera)

        # 2. CABECERA TABLA (Fila 5 -> Indice 4)
        cabecera_tabla = ['Empresa', 'Nro. factura', 'Tipo Registro', 'Fecha C.', 'Cliente', 'Guias Transp.', 'Guias Remit.',
         'Ruta', 'Detalle', 'Placas', 'Conductor', 'Moneda', 'Sub Total', 'Total Inc. Igv', '', 'Total Facturado', 'Saldo Pendiente']
        
        for col_idx, dato in enumerate(cabecera_tabla):
            estilo = factory.fmt_header
            # Estilos especificos para col 16 y 17 (Indices 15 y 16)
            if col_idx == 15: # Total Facturado
                 estilo = factory.fmt_header_green
            elif col_idx == 16: # Saldo Pendiente
                 estilo = factory.fmt_header_blue
            
            ws.write(4, col_idx, dato, estilo)

        # 3. DATOS (Filas 6 en adelante -> Indice 5)
        tfilas = len(self.rst_detalle)
        fila_excel = 5 # Comienza en fila 6 (indice 5)
        
        for i, data in enumerate(self.rst_detalle):
            # Barra de progreso
            avanza = (float(i)/tfilas)*100
            self.barra.emit(avanza)

            empresa = data[0]
            estado = data[1]
            total_fact = data[15] 
            saldo_pend = data[16]
            
            # Iterar columnas
            for col_idx, dato in enumerate(data):
                # Determinar estilo base según columna
                estilo_celda = factory.fmt_left # Default
                
                # Logica de alineación y tipo de dato
                # Col indices: 0=Empresa, 1=Factura, etc.
                if col_idx in [3, 5, 6, 9, 11]: # Centro (Indices ajustados de tu [4,6,7,10,12])
                    estilo_celda = factory.fmt_center
                    if col_idx == 3: # Fecha
                         estilo_celda = factory.fmt_date
                elif col_idx in [12, 13, 15, 16]: # Derecha Numericos
                    estilo_celda = factory.fmt_number
                
                # --- LOGICA CONDICIONAL ---
                
                # 1. Color de Texto (Estado) - Afecta Columna 2 (Indice 1)
                if col_idx == 1:
                    if estado == 'Pendiente': estilo_celda = factory.fmt_txt_rojo
                    elif estado == 'Sin Factura': estilo_celda = factory.fmt_txt_azul
                    elif estado == 'Anulada': estilo_celda = factory.fmt_txt_morado
                
                # 2. Color de Fondo (Empresa) - Afecta Columna 1 (Indice 0)
                if col_idx == 0:
                    if empresa == 'Lotransa': estilo_celda = factory.fmt_bg_amarillo
                    elif empresa == 'Translogistic': estilo_celda = factory.fmt_bg_celeste
                    elif empresa == 'Paucar Inter': estilo_celda = factory.fmt_bg_verde

                # 3. Datos Cero
                valor_final = dato
                if col_idx == 15 and total_fact == 0: valor_final = '-'
                if col_idx == 16 and saldo_pend == 0: valor_final = '-'

                ws.write(fila_excel, col_idx, valor_final, estilo_celda)
            
            fila_excel += 1

        # Borrar columna 15 (Indice 14) que estaba vacía en cabecera?
        # XlsxWriter no tiene 'delete_cols'. 
        # TRUCO: Simplemente 'ocultamos' la columna o no escribimos en ella si no la queremos.
        # En tu código original: hoja.delete_cols(15). 
        # La columna 15 es la que tiene indice 14 ('') en tu array.
        # Opcion: set_column(14, 14, options={'hidden': True})
        ws.set_column(14, 14, None, None, {'hidden': True}) 

        # Freeze panes en H6 (Fila 5, Col 7)
        ws.freeze_panes(5, 7)
        # Autofilter A5:P5 -> (4, 0) a (4, 15)
        ws.autofilter(4, 0, 4, 16)

        # 4. RESUMEN EN CABECERA (Filas 1,2,3 -> Col E y F)
        # E -> Indice 4, F -> Indice 5
        labels = ['Total Fletes  :', 'Total Facturado  :', 'Total Saldo Pendiente  :']
        # Formulas (Indice de fila final es fila_excel)
        # OJO: SUBTOTAL(109) en excel ignora ocultas.
        # Rangos: N(13), O(14-oculta?), P(15)?
        # Revisa tus indices originales. N=14, O=15, P=16 (base 1) -> Indices 13, 14, 15
        # Como borraste la col 15 en openpyxl, los indices se movian.
        # Aquí ocultamos col 14. Entonces:
        # Col 13 (M) -> Subtotal, Col 15 (O) -> Total Fact, Col 16 (P) -> Saldo
        
        # Ajustemos letras manualmente para XlsxWriter (usa nombre de celda estilo A1)
        rango_fin = fila_excel # XlsxWriter row index para string es +1
        
        ws.write('E1', labels[0], factory.fmt_resumen_label)
        ws.write_formula('F1', f'=SUBTOTAL(109, N6:N{rango_fin})', factory.fmt_resumen_val_black)

        ws.write('E2', labels[1], factory.fmt_resumen_label)
        ws.write_formula('F2', f'=SUBTOTAL(109, P6:P{rango_fin})', factory.fmt_resumen_val_green) # Columna P es la 15 (Total Facturado)

        ws.write('E3', labels[2], factory.fmt_resumen_label)
        ws.write_formula('F3', f'=SUBTOTAL(109, Q6:Q{rango_fin})', factory.fmt_resumen_val_blue) # Columna Q es la 16 (Saldo)

        print(time.time() - ini, 'segundos')
        # Guardar
        return factory.cerrar_libro()