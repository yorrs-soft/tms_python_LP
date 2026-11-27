from PyQt5.QtCore import (Qt)
from PyQt5.QtWidgets import ( QAbstractItemView )


def formatoTabla(nameTabla, lanchos, self):
	nameTabla.setEditTriggers(QAbstractItemView.NoEditTriggers)          # Deshabilitar edición
	nameTabla.setDragDropOverwriteMode(False)                            # Deshabilitar el comportamiento de arrastrar y soltar
	nameTabla.setSelectionBehavior(QAbstractItemView.SelectRows)          # Seleccionar toda la fila
	# nameTabla.setTextElideMode(Qt.ElideRight)                           # Especifica dónde deben aparecer los puntos suspensivos "..." cuando se muestran textos que no encajan
	nameTabla.setWordWrap(True)                                         # Establecer el ajuste de palabras del texto 
	nameTabla.setRowCount(0)                                            # Establecer el número de filas
	nameTabla.horizontalHeader().setDefaultAlignment(Qt.AlignHCenter|Qt.AlignVCenter|
													Qt.AlignCenter)    # Alineación del texto del encabezado
	nameTabla.horizontalHeader().setHighlightSections(False)            # Deshabilitar resaltado del texto del encabezado al seleccionar una fila
	# nameTabla.horizontalHeader().setStretchLastSection(True)             # Hacer que la última sección visible del encabezado ocupa todo el espacio disponible
	nameTabla.verticalHeader().setVisible(False)                        # mostrar / Ocultar encabezado vertical

	# nameTabla.verticalHeader().setDefaultSectionSize(21)               # Establecer altura de las filas
	# nameTabla.verticalHeader().setMinimumSectionSize(21)               # Establecer altura de las filas


	# ................... configuramos la tabla ....................... 

	columnastb = nameTabla.columnCount()

	fuentecontenido = self.font()
	fuentecontenido.setFamily("Calibri")
	fuentecontenido.setPointSize(8)

	fuenteCabecera =self.font()
	fuenteCabecera.setFamily("MS Shell Dlg 2")
	# fuenteCabecera.setBackground("red")
	fuenteCabecera.setPointSize(8)

	fuenteColumna =self.font()
	fuenteColumna.setFamily("Calibri")
	fuenteColumna.setPointSize(8)

	nameTabla.setColumnCount(columnastb) 
	nameTabla.horizontalHeader().setVisible(True)
	nameTabla.setFont(fuentecontenido) 	 	
	nameTabla.horizontalHeader().setFont(fuenteCabecera)
	nameTabla.verticalHeader().setFont(fuenteColumna)

	# nameTabla.horizontalHeader().setStyleSheet( "QHeaderView::section { border-bottom: 1px solid gray; }") 
	# nameTabla.horizontalHeader().setStyleSheet(stylesheet)
	# nameTabla.verticalHeader().setStyleSheet(stylesheet)

	# FFFACD
	for indice, ancho in enumerate(lanchos, start=0):
		nameTabla.setColumnWidth(indice, ancho)


def estiloQframe ( self):
	# color_tab = '#3D96F0'
	color_tab = 'rgba(61, 150, 240, 0.68)'
	color_border = '#D5D8DC'
	color_border_2 = 'rgba(0,0,0, 0.100)'
 
	# fondo_primary = 'rgba(52, 166, 244, 0.5)'
	fondo_primary_hover = '#BABABA'
	fondo_primary_border = '#A6A6A6'
	fondo_primary = '#C9C9C9'
	txt_primary = '#fff'

	seleccion_suave_tabla = "rgba(232, 241, 252, 0.650)"
	seleccion_suave_tabla_2 = "rgba(232, 241, 252, 0.920)"
  
	self.estiloFrame =  f'''

	QFrame {{
		color:#273746;
	}}
	
	QFrame QToolButton, QFrame QCheckBox{{
		color: #273746;
		color: #2C3E50
	}}

	
	QFrame#frame_sw {{
		background-color: #f0f4f9;
	}}

	QFrame#frame {{
		background-color: #e8eaed;
	}}

	QFrame#navegacion {{
		border: 1px solid #D5D8DC;
		border-radius:3px;
		background:#FDFEFE;
	}}

	QFrame#frame_bottom, QFrame#frame_top {{
		border:none;
		background-color: #f1f1ef;
		background-color: #f3f4f5;
	}}

	/* formato de toolbars de menus ......................................... */

	QToolBar {{
    	background: #EAECEE;
    	border: none;
	}}
	

	/* formato de frame contenedores ......................................... */

	QFrame#contenidoft, QFrame#contenido, QFrame#Ffiltros {{
		border: 1px solid #ABB2B9;
		border-radius:2px;
	}}

	QFrame#fruca {{
		border:0px solid rgb(247, 247, 247);
		border-bottom: 1px solid #85C1E9;

	}}

    /* formato de Qgroupbox ................................................... */

	QGroupBox {{
		border:1px solid {color_border_2};
		border-radius:2px;
		margin-top:8px;
		color: #ABB2B9
	}}

	QGroupBox::title {{
		subcontrol-position: top left;
		margin-top: -12px;
		padding-right: 5px;
		color: #566573;
	}}


    /* formato de tablas ...................................................... */

    QListWidget {{
    	border:0px solid #ABB2B9;
    	border:1px solid #808B96;
    	border-radius: 2px;
    }}

    
    QTableWidget{{ 
		gridline-color: #E5E8E8;
		margin-right:4px;
		border-radius:2px;
		color : #2C3E50;
		background-color: #fdfefe;
		selection-background-color: #CBE1F5;
		/* selection-background-color: rgba(203, 225, 245, 0.65); */
		selection-background-color: {seleccion_suave_tabla_2};
		selection-color:#393939;
	}}
 	
   
    QTableWidget ::section:verticalHeader {{
		Background-color:rgb(190,1,1);
		border-bottom :1px solid #808B96; 
		border-left :1px solid #BDC3C7; 
		border-right :1px solid #BDC3C7; 
	}}

    QTableWidget ::section:horizontalHeader {{
		background : #E6EEFA;
		border-bottom :1px solid #BDC3C7; 
		border-left : 0px solid #BDC3C7; 
		border-right : 1px solid #BDC3C7; 
		height:24px;
		border-radius:0px;
		color: #2C3E50;	
	}}
     

  	/* -- Framees Especiales ..................................... */
  	#border_top {{
  		border:none;
  		border-top: 1px solid #BDC3C7,
  	}}

  	#border_bottom {{
  		border:none;
  		border-bottom: 1px solid #BDC3C7,
  	}}

  	/* Formularios ............................................... */

    QFrame#marcodatos, QFrame#frameguias {{
    	border:1px solid #ABB2B9;
    	border-radius:2px;
	
    }}

    QCheckBox {{
    	color:#2C3E50;
    }}

   
    QCheckBox:focus {{
    	background:#D4E6F1;
    	border-radius:2px;
    }}

    QLineEdit, QComboBox, QDateEdit {{
    	border:1px solid #cfd2d5;
    	border-radius: 2px;
    	color : #2C3E50;
    	font-family : Calibri;
    	background: #FBFCFC;
    }}

    QLineEdit {{
		padding-left:1px;
    }}

    QLineEdit:focus, QDateEdit:focus, QComboBox:focus {{
    	border:1px solid #ABB2B9;
    	border-radius:2px;
    	background:#D4E6F1;
    	background:  rgba(212, 230, 241, 0.750);
    	color : #2C3E50;
    	font-family : Calibri;
    }}

    QLineEdit#labelid {{
    	border:1px solid #1F618D;
    	background : #EAEDED;
    }}



  /* formato de botones .................................... */

	QFrame#frameFormularioss QToolButton:hover, QFrame#contenidofts QToolButton:hover, 
	QFrame#frameFormularios QToolButton:focus,
	 QFrame#contenidofts QToolButton:focus  {{

		border-radius:2px;
		border:1px solid #1A5276;
		background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
		                                      stop: 0 #f6f7fa, stop: 1 #dadbde);

		background:#2471A3;
		color: #F8F9F9;

	}}	


	/* ========================================================================================== */

	/* background-color: #2980B9; */

	QTabWidget::pane {{
		border-bottom: 0px solid #D5D8DC;	
		border-radius: 2px;	
		margin-top:2px ;
		padding: 1px 0px;
	}}

	QTabBar::tab {{
		border-radius:2px;
		border: 1px solid {color_border};	
		margin-right : 3px;
		font-family : Calibri;	
	}}

	QTabBar::tab:selected {{
		color: #FBFCFC;
		color: #000000;
		border: 1px solid {color_tab};
		border-radius:2px;
		background-color: {color_tab};
		margin-right : 3px;
		height: 17px;
		padding: 1px 0px;
		font-family : Calibri;
	}}


	/* ========================================================================================== */

	QTabBar#tbespecial::tab:selected {{
		color: #2C3E50;
		border: 1px solid #808B96;
		border: 1px solid #AED6F1;
		border-radius:2px;
		background-color: #AED6F1;
		border-bottom:1px solid #AED6F1; ;
		padding:2px ;
		width: 17px;
		font-family : Calibri;
	}}



	/* calendario --------------------------------------------  */

	QCalendarWidget QToolButton {{
	  	height: 20px;
	  	font-size: 10px;
	  	icon-size: 14px, 14px;
	  	color: #F0F3F4;
	 }}

	/* -- Clase para fila seleccionada tabla ................... */
	QTableWidget[class~="tabla-selection"] {{	
		gridline-color: #f0f0f0;
		border: 1px solid #dcdcdc;
		selection-background-color: #e8f0fe;
		selection-background-color: #CBE1F5;
		selection-color: #202124;
	}}

	QTableWidget[class~="tabla-selection-fila"] {{	
		selection-background-color: rgba(222,222,222, 0.750);
	}}

	QTableWidget[class~="tabla-grid"] {{	
		gridline-color: #f0f0f0;
		border: 1px solid #dcdcdc;
	}}

	QTableWidget[class~="tabla-reporte"] {{
	    background-color: #ffffff;
	    alternate-background-color: #f8f9fa; /* Filas alternas */
	    gridline-color: #e0e0e0;
	}}

	QTableWidget[class~="tabla-reporte"]::item:selected {{
    	background-color: #D6EAF8;
    	color: #1B4F72;
	}}

	QTableWidget[class~="tabla-reporte"] QHeaderView::section {{
	    background-color: #34495E;
	    color: white;
	    font-weight: bold;
	    border: 1px solid #2C3E50;
	}}

	/* --- ESTILO PARA TABLAS DE EDICIÓN (Más llamativa) --- */
	QTableWidget[class~="tabla-edicionG"] {{
		border: 2px solid #3D96F0;
	}}

	QTableWidget[class~="tabla-edicion"]::item:hover {{
		background-color: rgba(61, 150, 240, 0.1); 
	}}


	/* --- ESTILO PARA BOTONES ------------------------------ */
	
	QToolButton[class~="btn-primary"] {{
		background-color: {fondo_primary};
		border-radius: 2px;
	}}

	QToolButton[class~="btn-primary"]:hover,
	QToolButton[class~="btn-primary"]:focus
	{{	
		background-color: {fondo_primary_hover};
		border: 1px solid {fondo_primary_border};
	}}

	/* --- ESTILO COLOR OPACO -------------------------------- */
	QLineEdit[class~="color-gris"] {{
		color: rgba(55, 65, 81, 0.850);
	}}
	
	
	/* --- FONDO IMPORTES -------------------------------- */
	QLineEdit[class~="fondo-importe"] {{
		border:1px solid #FFFBD1;
		border-radius: 2px;
		margin-right: 4px;
		background: #FFFBE0;
	}}


	QLabel[class~="style-pipe"] {{
		border:none;
		border-left:1px solid rgba(0,0,0,0.215);
		padding-right: 40px;
	}}


	QTableWidget[class~="style-seleccion-suave-tabla"]{{
		color : #2C3E50;
		selection-background-color: {seleccion_suave_tabla};
		selection-color: #2C3E50;
	}}


	/* ----------------- CHECKEADOS ----------------*/

	QToolButton:checked[class="style-boton-checkeado"]{{
		border:1px solid;
		height: 25px;
		width: 35px;
	}}

	'''

