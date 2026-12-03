

class ColoresApp:
    def __init__(self) :
        self._inicializar_colores()

    @staticmethod
    def interpolar_hex(hex_a, hex_b, factor):
        """factor: 0.0 = hex_a, 1.0 = hex_b"""
        hex_a = hex_a.lstrip('#') #type:ignore
        hex_b = hex_b.lstrip('#')
        r_a, g_a, b_a = int(hex_a[0:2], 16), int(hex_a[2:4], 16), int(hex_a[4:6], 16)
        r_b, g_b, b_b = int(hex_b[0:2], 16), int(hex_b[2:4], 16), int(hex_b[4:6], 16)
        r = round(r_a + (r_b - r_a) * factor)
        g = round(g_a + (g_b - g_a) * factor)
        b = round(b_a + (b_b - b_a) * factor)
        return f"#{r:02x}{g:02x}{b:02x}"
        
    def _inicializar_colores(self):
        self.color_celdas_tb = "#fcfdfd"
        self.color_vacio = "#fcfdfd"
        
        self.color_default = self.color_vacio
        self.color_sinempresa = "#EDEDED"
        self.color_lotransa = "#FFFFEA"
        self.color_translogistic = "#D6EAF8"
        # self.color_paucar_inter = "#D5F5E3"
        self.color_paucar_inter = "#DAF6E6"
        
        self.color_asientos = "#DBD8E4"
        self.color_floral = '#FFFAF0'
        self.color_floral_200 = '#FFF5E0'
        self.color_floral_300 = '#FFF2D6'
        self.color_letra = "#2C3E50"
        self.color_limon = '#D5F5E3'

        self.color_azul_monto = "#2E86C1"
        self.color_rojo_monto = '#CD6155'

        # -- colores enabled ------------
        self.color_enabled = "#e8e8e3"
        self.color_grey = "#e5e7eb"
        self.color_gris_100 = "#f3f4f6"
        self.color_gris_200 = "#e5e7eb"
        self.color_gris_150 = self.interpolar_hex(self.color_gris_100, self.color_gris_200, 0.5)
        self.color_gris_300 = "#d1d5dc"

        self.color_rojo_100 = "#ffe2e2"
        self.color_rojo_200 = "#F54927"

        self.color_marfil_50 = "#f7fee7"
        self.color_marfil_100 = "#ecfcca"
        self.color_marfil_150 = self.interpolar_hex(self.color_marfil_50, self.color_marfil_100, 0.4)

        self.color_indigo_100 = "#EEF2FF"
        self.color_aceituna_50 = "#FBFBF9"
        self.color_aceituna_100 = "#F4F4F0"
        self.color_aceituna_200 = "#e8e8e3"
        

        # -- color letras ---------------
        self.color_letra_azulado = "#62748e"
        self.color_eliminado = "#D16D5C"

        self.color_text_box = "#FBFCFC"
        self.color_focus_filtro = '#F9E79F'
    
    def get_empresa_colores(self):
        self.empresa_colores = {
            '0': self.color_default,
            '1': self.color_default,
            '2': self.color_lotransa,
            '3': self.color_translogistic,
            '4': self.color_paucar_inter,
        }
        return self.empresa_colores


    def get_empresa_colores_nombre(self):
        self.empresa_colores = {
            '-': self.color_default,
            'Transcargo': self.color_default,
            'Lotransa': self.color_lotransa,
            'Translogistic': self.color_translogistic,
            'Paucar Inter': self.color_paucar_inter,
        }
        return self.empresa_colores



    # # variables de estados 
    # self.pendientest  = "#F1948A"
    # self.facturadost  = "#2ECC71"
    # self.parcial      = "#3498DB"
    # self.vencido      = "#F7DC6F"
    # self.oficina      = "#3498DB"

    # # self.gpdte          = "#EC7063"
    # self.gpdte            = "#F1948A"
    # # self.gft            = "#2ECC71"
    # self.gft          = "#7DCEA0"
    # self.gsft         = "#1A84F5"

    # # COLORES GENERALES .................
    # self.guia_anulada     = '#E74C3C'
    # self.guia_sinft       = '#2E86C1' 
    # self.color_edicion    = '#F7FFBD' 

    # self.color_enabled = "#D0D3D4"
    # # MODULO FACTURA VENTAS
    # # self.ft_anulada     = '#414141'
    # self.ft_anulada       = '#566573'
    # self.color_noaplica   = '#069344'
    # self.color_ok     = '#0E1CEE'

    # # color montos
    # self.color_facturado = '#2E86C1'
    # self.color_pactado     = '#138D75'

    # self.color_periodo     = '#2E86C1'

    # # color tabla y contenido
    # self.color_tabla ='#FDFEFE'
    # self.color_celdas_tb = '#FBFCFC'
    # self.color_celdas_tb = '#fcfdfd'
    
    # self.color_celdas_facturas = '#EBDEF0'
    # self.color_celdas_bloqueada = '#7FB3D5'
    # self.color_select = '#28B463'
    # # self.columnac = '#FCF4D0'
    # self.columnac = '#FCF3CF'
    # self.columna_salida = '#D4EFDF'
    # self.columnac_2 = '#EBDEF0'

    # # self.color_ambar = '#FCF3CF'
    # self.color_ladrillo = '#C65911'
    # self.color_montos = 
    # self.color_naranja = '#F8CBAD'
    
    # self.color_ambar = '#FFFFEA' 
    # self.color_ambar_2 = '#ffffdc'
    # self.color_limon = '#D5F5E3'
    # self.color_celestePastel = '#D6EAF8'
    # self.color_transcargo = '#ECF0F1'
    # self.color_lotransa = '#FFFFEB'

    # # self.color_naranja_suave = '#FAD7A0'

    # self.color_pastel = '#FCE4D6'
    # self.color_ambar_suave = '#FFF2CC'
    # # self.color_celestePastel = '#FDEBD0'
    # self.color_ingreso = '#2E86C1'
    # self.color_egreso = '#E74C3C'
    # self.color_yellow_suave = '#ffffdc'
    
    # self.color_sinfactura = '#DBDBDB'


    # # ..............................
    # self.color_vencido = "#F01F0A"
    # # self.color_porvencer = '#09AC3B'
    # self.color_pendiente = '#D75039'
    # self.color_porvencer = '#00B050'
    # self.color_pagada = '#00ADEA'
    # self.color_parcial = '#8037B7'
    # self.color_normal = '#595959'

    # self.color_negativo = '#E74C3C'
    # # ...............................
    # self.color_asociada = '#279D92'
    # self.color_vencido_rpt= "F01F0A"
    # self.color_porvencer_rpt = '1E8449'
    # self.color_parcial_rpt = '016BCD'
    # self.color_finalizada_rpt = '2E86C1'

    # # ...............................
    # self.color_facturas = '#FFF2CC'
    # self.color_guias  = '#DFE2E5'
    # # self.color_guias  = '#E2EFDA'
    # # self.color_asientos_bajo = '#DFDDE7'
    # self.color_asientos_bajo = '#E4E2EA'
    # # self.color_asientos = 219, 216, 228, 70
    # # self.color_asientos = '#F1F0E8'


