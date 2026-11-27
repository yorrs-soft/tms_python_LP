from PyQt5.QtCore import Qt
import time


from Modulos.Herramientas.barra_estado import (opcionesBarraEstado, SharedData, 
    ParamExtras, SharedDataAdicional)

from .tabla_filtros_cotizacion import reportTablaCotizaciones
from .report_master_fletes import reportTablaMasterFletes

# -- Optimizacion de reportes usando rust ...
from .report_master_guias_rust import reportTablaMasterGuias
from .report_master_guias_simplificado_rust import reportTablaMasterGuiasSimplificado
from .report_master_guias_finanzas_rust import reportTablaMasterGuiasFinanzas

from .report_cuentas_por_cobrar import reportTablaCxC
from .report_cuentas_por_cobrar_join import reportTablaCxcJoin
from .report_guias_sinfactura import reportTablaGuiasXc

from .report_compras_movimiento import reportComprasMovimiento

from ..consultas_exportacion import sentenciasExportaciones


class ProxyBarra:
    """
    Interceptor que convierte el 0-100% del reporte de Excel
    en un rango relativo (ej: 50-100%) para la barra principal.
    """
    def __init__(self, senal_original, inicio=50):
        self.senal = senal_original
        self.inicio = inicio
        self.rango = 100 - inicio # El espacio que nos queda (ej: 50%)

    def emit(self, porcentaje_excel):
        # Matemáticas: Si Excel dice 50%, y mi rango es 50-100:
        # Resultado = 50 + (50 * 0.5) = 75%
        valor_real = self.inicio + int(porcentaje_excel * (self.rango / 100))
        self.senal.emit(valor_real)


class exportarTablaDetallado():
    def __init__(self,  parent=None):
        super().__init__()
        self.parent = parent
        
        self.consultas = sentenciasExportaciones
        
        self.modulo = opcionesBarraEstado()
        self.param_filtro = SharedData().param_filtro # type: ignore
        self.param_filtro_adicional = SharedDataAdicional().param_filtro_adicional # type: ignore
        self.param_extras = ParamExtras().param_extras # type: ignore
        
        # generamos una copia de los filtros antes de que se elimine el 1er elemento :
        self.param_original = self.param_filtro.copy()
        try:
            self.param_original_adicional = self.param_filtro_adicional.copy()
        except:
            pass
    
    def array_modulos_para_filtro(self):    
        values = {
            'UiMainCotizacion' :  self.consultas().report_cotizaciones,
            'UiMainCotizacion_r' :  self.consultas().report_cotizaciones_rapida,

            # MASTER FLETES ......................
            'uiMainMaster' :  self.consultas().report_master_fletes,

            # MASTER GUIAS .......................
            'uiMasterGuias_simplificado' :  self.consultas().report_master_guias_simplificado,
            'uiMasterGuias' :  self.consultas().report_master_guias,
            'uiMasterGuias_finanzas' :  self.consultas().report_masterguias_finanzas,
            
            # FINANZAS ..........................
            'UiMainCuentasPorCobrar_simple' :  self.consultas().report_cuentas_por_cobrar_simple,
            'UiMainCuentasPorCobrar_join' :  self.consultas().report_join_facturas_guias,
            'UiDetalleGuiasXCobrar' :  self.consultas().report_guias_x_cobrar,

            # FACTURAS - COMPRAS - VENTAS .......
            # 'uiFacturasCompras' : self.consultas().report_compras,
            'Compras_movimiento_finanzas' : self.consultas().report_compras_movimientos_finanzas
        }
        return values.get(self.modulo.get_valor_modulo())

    def array_report_por_modulo(self):
        values = {
            'UiMainCotizacion' :  reportTablaCotizaciones,

            # MASTER FLETES .................
            'uiMainMaster' :  reportTablaMasterFletes,

            # MASTER GUIAS ..................
            'uiMasterGuias_simplificado' :  reportTablaMasterGuiasSimplificado,
            'uiMasterGuias' :  reportTablaMasterGuias,
            'uiMasterGuias_finanzas': reportTablaMasterGuiasFinanzas,
            
            # FINANZAS ..................
            'UiMainCuentasPorCobrar_simple' :  reportTablaCxC,
            'UiMainCuentasPorCobrar_join' :  reportTablaCxcJoin,
            'UiDetalleGuiasXCobrar' :  reportTablaGuiasXc,

            # FACTURAS - COMPRAS - VENTAS .......
            'Compras_movimiento_finanzas' : reportComprasMovimiento
        }

        return values.get(self.modulo.get_valor_modulo())

    def exporta_report_excel(self, barra):
        MODULOS_CON_RUST = [
            'uiMasterGuias_simplificado',
            'uiMasterGuias',  
            'uiMasterGuias_finanzas',
            'GastosMantenimientoView'
        ]

        nombre_modulo = self.modulo.get_valor_modulo()
        usar_motor_rust = nombre_modulo in MODULOS_CON_RUST

        ini = time.time()

        # ---------------------------------------------------------
        # FASE 1: ANTES DE LA CONSULTA (UI)
        if usar_motor_rust:
            barra.emit(-2) 

        # ---------------------------------------------------------
        # FASE 2: CONSULTA SQL
        if nombre_modulo[-4:].upper() == "JOIN":
            rst = self.array_modulos_para_filtro()(self.param_filtro, self.param_filtro_adicional, self.param_extras) # type: ignore
        else:
            rst = self.array_modulos_para_filtro()(self.param_filtro, self.param_extras) # type: ignore
       
        # volvemos a guardar el valor filtro.
        self.reasignacion_params()
        
        # ---------------------------------------------------------
        # FASE 3: PREPARAR BARRA PARA EL REPORTE
        if usar_motor_rust:
            # 1. Saltamos al 50% (señal de que la SQL terminó)
            barra.emit(50)
            barra_final = ProxyBarra(barra, inicio=50)
        else:
            # 1. Reseteamos la barra a 0 (Rango 0-100 real)
            barra.emit(0)
            barra_final = barra
        

        print(f"SQL Time: {time.time() - ini:.4f}s | Modulo: {nombre_modulo} | Rust: {usar_motor_rust}")
        # Ejecutamos el reporte pasando la barra adecuada
        return self.array_report_por_modulo()(rst, barra_final, self.parent).crea_reporte() # type: ignore

    def reasignacion_params(self):
        self.modulo.asigna_valores_param(self.param_original) 
        try:
            self.modulo.asigna_valores_param_adicional(self.param_original_adicional) 
        except:
            pass
