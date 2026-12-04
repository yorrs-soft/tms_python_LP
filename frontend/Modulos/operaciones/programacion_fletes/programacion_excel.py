import re
from datetime import date, datetime
from math import isfinite
from zipfile import BadZipFile

import pandas as pd


class LeerProgramacionExcel:
    COLUMNAS = (
        "ruc",
        "fechaProgramacion",
        "tracto",
        "acoplado",
        "idConductor",
        "origen",
        "destino",
        "detalle",
        "montoFlete",
    )
    FORMATOS_FECHA = ("%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d", "%Y-%m-%d")

    def __init__(self, ruta_archivo: str):
        self.ruta_archivo = ruta_archivo

    def get_leer_excel(self, usuario: str) -> dict:
        try:
            tabla = pd.read_excel(
                self.ruta_archivo, sheet_name="Hoja1", header=None,
                dtype=object, keep_default_na=False, engine="openpyxl",
            )
        except (OSError, ValueError, BadZipFile) as exc:
            raise ValueError(f"No se pudo leer la hoja Hoja1: {exc}") from exc

        if tabla.empty:
            raise ValueError("La hoja Hoja1 está vacía.")

        encabezados = pd.Index(tabla.iloc[0].astype(str).str.strip())
        columnas_repetidas = encabezados[encabezados.duplicated() & encabezados.isin(self.COLUMNAS)]
        if not columnas_repetidas.empty:
            raise ValueError(f"Columnas repetidas: {', '.join(columnas_repetidas.unique())}.")

        faltantes = [columna for columna in self.COLUMNAS if columna not in encabezados]
        if faltantes:
            raise ValueError(f"Faltan estas columnas: {', '.join(faltantes)}.")

        filas = tabla.iloc[1:].set_axis(encabezados, axis="columns")
        filas = filas[list(self.COLUMNAS)].replace(r"^\s*$", pd.NA, regex=True).dropna(how="all")
        if filas.empty:
            raise ValueError("La hoja Hoja1 no contiene viajes para importar.")

        programaciones = []
        for indice, valores in filas.to_dict(orient="index").items():
            fila_excel = int(indice) + 1
            try:
                programaciones.append(self._armar_programacion(valores, fila_excel, usuario))
            except ValueError as exc:
                raise ValueError(f"Fila {fila_excel}: {exc}") from exc

        return {"programaciones": programaciones}

    @classmethod
    def _armar_programacion(cls, valores: dict, fila_excel: int, usuario: str) -> dict:
        vacios = [
            columna for columna in cls.COLUMNAS
            if columna != "detalle" and pd.isna(valores[columna])
        ]
        if vacios:
            raise ValueError(f"completa los campos {', '.join(vacios)}.")

        return {
            "fila_excel": fila_excel,
            "ruc": str(valores["ruc"]).strip(),
            "fechaProgramacion": cls._fecha_iso(valores["fechaProgramacion"]),
            "tracto": str(valores["tracto"]).strip(),
            "acoplado": str(valores["acoplado"]).strip(),
            "idConductor": str(valores["idConductor"]).strip(),
            "origen": str(valores["origen"]).strip(),
            "destino": str(valores["destino"]).strip(),
            "detalle": "" if pd.isna(valores["detalle"]) else str(valores["detalle"]).strip(),
            "montoFlete": cls._convertir_monto(valores["montoFlete"]),
            "usuario": str(usuario),
        }

    @classmethod
    def _fecha_iso(cls, valor) -> str:
        if isinstance(valor, datetime):
            return valor.date().isoformat()
        if isinstance(valor, date):
            return valor.isoformat()
        if isinstance(valor, str):
            for formato in cls.FORMATOS_FECHA:
                try:
                    return datetime.strptime(valor.strip(), formato).date().isoformat()
                except ValueError:
                    continue
        raise ValueError("fechaProgramacion no es válida. Usa una fecha de Excel o DD/MM/AAAA.")

    @staticmethod
    def _convertir_monto(valor) -> float:
        texto = str(valor).strip()
        if "," in texto and not re.fullmatch(r"[+-]?[0-9]{1,3}(?:,[0-9]{3})+(?:\.[0-9]+)?", texto):
            raise ValueError("montoFlete debe ser numérico. Ejemplo: 8,500.00.")
        try:
            monto = float(texto.replace(",", ""))
        except ValueError as exc:
            raise ValueError("montoFlete debe ser un número.") from exc
        if not isfinite(monto):
            raise ValueError("montoFlete debe ser un número finito.")
        return monto
