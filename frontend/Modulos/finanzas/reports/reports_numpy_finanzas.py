from datetime import date
from decimal import Decimal
from pathlib import Path

from PyQt5.QtGui import QColor, QIcon, QBrush
from generales.colores_app import ColoresApp
import numpy as np
from PyQt5 import uic
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (QDialog, QTreeWidgetItem)


from Modulos.Herramientas.ruta_relativa import resolver_ruta as rtv

qtCreatorFile = rtv("UI/finanzas/cuentas_por_cobrar/reporte_facturas_vencidas.ui") 
ui_form, QtBaseClass = uic.loadUiType(qtCreatorFile) 

class ReporteFinanzasNumpy(QDialog, ui_form):
    def __init__(self, facturas, fecha_corte=None, parent=None) -> None:
        super().__init__(parent) 

        self.setupUi(self)
        self.setWindowTitle("report. Facturas pendientes")
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setWindowFlag(Qt.MSWindowsFixedSizeDialogHint, True)

        self.colores = ColoresApp()
        
        reporte = self.generar_reporte_vencidas(facturas, fecha_corte)
        self.llenar_arbol_facturas_vencidas(self.tree_facturas_vencidas, reporte)

        anchos = (300, 80, 110, 100, 120)
        for indice, ancho in enumerate(anchos, start=0):
            self.tree_facturas_vencidas.setColumnWidth(indice, ancho)

        self.label_fecha.setText(f"{fecha_corte:%d-%m-%Y}")
        self.bt_exportar.setIcon(QIcon(':/icons/exportarxls'))
   

    def generar_reporte_vencidas(self, facturas, fecha_corte=None):
        """Agrupa los saldos vencidos por RUC y ordena los documentos por vencimiento."""
        facturas = list(facturas)
        fecha_corte = fecha_corte or date.today()
        vencimientos = np.array(
            [factura.fecha_vcto for factura in facturas], dtype="datetime64[D]"
        )
        dias_atraso = (np.datetime64(fecha_corte, "D") - vencimientos).astype(np.int64)
        saldos_centavos = np.array(
            [int(factura.saldo * 100) for factura in facturas], dtype=np.int64
        )
        rucs = np.array([factura.ruc for factura in facturas], dtype=str)

        vencidas = np.flatnonzero((dias_atraso > 0) & (saldos_centavos > 0))
        rucs_vencidos = rucs[vencidas]

        reporte = []
        for ruc in np.unique(rucs_vencidos):
            indices = vencidas[rucs_vencidos == ruc]
            indices = indices[np.argsort(vencimientos[indices], kind="stable")]
            primera = facturas[indices[0]]
            total_centavos = int(saldos_centavos[indices].sum())

            reporte.append({
                "ruc": str(ruc),
                "razon_social": primera.razon_social,
                "cantidad": int(indices.size),
                "vencimiento_mas_antiguo": primera.fecha_vcto,
                "total_vencido": Decimal(total_centavos).scaleb(-2),
                "facturas": [
                    {
                        "numero_factura": facturas[indice].numero_factura,
                        "fecha_vcto": facturas[indice].fecha_vcto,
                        "dias_atraso": int(dias_atraso[indice]),
                        "saldo": Decimal(int(saldos_centavos[indice])).scaleb(-2),
                    }
                    for indice in indices
                ],
            })

        return sorted(reporte, key=lambda cliente: cliente["razon_social"].casefold())


    def llenar_arbol_facturas_vencidas(self, tabla, reporte):
        tabla.clear()

        # fondo = QBrush(QColor(self.colores.color_lotransa))
       
        for cliente in reporte:
            grupo = QTreeWidgetItem(tabla, [
                f"{cliente['razon_social']} ({cliente['ruc']})",
                str(cliente["cantidad"]),
                f"{cliente['vencimiento_mas_antiguo']:%d/%m/%Y}",
                "",
                f"S/ {cliente['total_vencido']:,.2f}",
            ])
            grupo.setToolTip(2, "Vencimiento más antiguo del cliente")
            grupo.setTextAlignment(1, Qt.AlignCenter)
            grupo.setTextAlignment(4, Qt.AlignRight | Qt.AlignVCenter) #type:ignore
            for columna in range(tabla.columnCount()):
                fuente = grupo.font(columna)
                fuente.setBold(True)
                grupo.setFont(columna, fuente)

            for factura in cliente["facturas"]:
                item = QTreeWidgetItem(grupo, [
                    factura["numero_factura"],
                    "",
                    f"{factura['fecha_vcto']:%d/%m/%Y}",
                    str(factura["dias_atraso"]),
                    f"S/ {factura['saldo']:,.2f}",
                ])
                
                item.setTextAlignment(3, Qt.AlignCenter)
                item.setTextAlignment(4, Qt.AlignRight | Qt.AlignVCenter) #type:ignore

        tabla.expandAll()
