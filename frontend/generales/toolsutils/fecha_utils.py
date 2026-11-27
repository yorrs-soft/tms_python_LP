from datetime import datetime, date, timedelta
from PyQt5.QtCore import QDate


class FechaUtils:
    """Utilidad centralizada para manejo de fechas en distintos formatos."""

    FORMATO_BD = '%Y-%m-%d'          # Para consultas SQL
    FORMATO_VISUAL = '%d-%m-%Y'      # Para mostrar al usuario
    FORMATO_QT = 'yyyy/MM/dd'        # Para widgets QDateEdit

    # --- Conversiones desde QDate ---
    @staticmethod
    def qdate_to_date(qdate: QDate) -> date:
        return qdate.toPyDate()

    @staticmethod
    def qdate_to_str(qdate: QDate, formato: str = FORMATO_BD) -> str:
        return qdate.toString(formato)

    # --- Conversiones desde str ---
    @staticmethod
    def str_to_date(texto: str, formato: str = FORMATO_BD) -> date:
        return datetime.strptime(texto, formato).date()

    @staticmethod
    def str_to_datetime(texto: str, formato: str = FORMATO_BD) -> date:
        return datetime.strptime(texto, formato).date()

    @staticmethod
    def str_to_date_str(texto: str, formato: str) -> str:
        """ Devuelve una fecha formato : 2026-01-01"""
        return datetime.strptime(texto, formato).strftime('%Y-%m-%d')

    @staticmethod
    def formatear_str_to_str(texto: str, formato_conversion: str, formato_salida:str) -> str:
        """ Devuelve una fecha segun el formato recibido"""
        try:
            return datetime.strptime(texto, formato_conversion).strftime(formato_salida)
        except:
            return '-'


    @staticmethod
    def fecha_str_to_qdate(texto:str, formato_texto:str):
        """ Recibe un string y lo devuelve una fecha formato : 01-01-2026 para qdate"""
        fecha = datetime.strptime(texto, formato_texto)
        return QDate(fecha.year, fecha.month, fecha.day)

    # --- Conversiones desde date/datetime ---
    @staticmethod
    def date_to_str(fecha: date, formato: str = FORMATO_BD) -> str:
        return fecha.strftime(formato)

    @staticmethod
    def date_to_qdate(fecha: date) -> QDate:
        return QDate(fecha.year, fecha.month, fecha.day)


    # --- Operaciones ---
    @staticmethod
    def restar_dias(fecha: date, dias: int) -> date:
        return fecha - timedelta(days=dias)

    @staticmethod
    def sumar_dias(fecha: date, dias: int) -> date:
        return fecha + timedelta(days=dias)

  

    # @staticmethod
    # def date_to_qdate(fecha: date) -> QDate:
    #     return QDate(fecha.year, fecha.month, fecha.day)

    # --- Utilidades generales ---
    @staticmethod
    def normalizar(fecha) -> date:
        """Acepta QDate, str, datetime o date y devuelve un date."""
        if isinstance(fecha, QDate):
            return fecha.toPyDate()
        if isinstance(fecha, datetime):
            return fecha.date()
        if isinstance(fecha, date):
            return fecha
        if isinstance(fecha, str):
            return datetime.strptime(fecha, FechaUtils.FORMATO_BD).date()
        raise TypeError(f"Tipo de fecha no soportado: {type(fecha)}")