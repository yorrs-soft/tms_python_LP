from dotenv import load_dotenv
import os

load_dotenv()


# x_API_KEY = os.getenv("X_API_KEY")
# JWT_SECRET = os.getenv("JWT_SECRET")

MYSQL_HOST = os.getenv("PATH_MYSQL_HOST")
MYSQL_USER = os.getenv("USER_MYSQL")
MYSQL_PASSWORD = os.getenv("PASSWORD_MYSQL")
MYSQL_DATA_BASE = os.getenv("DATABD_MYSQL")

path_base_servidor = os.getenv("PATH_RUTA_BASE", "\\SERVER-DELL\\File Pdf\\" )

PATH_TOKENS=f"{path_base_servidor}TOKENS"
ruta_guias_transporte = r"\\SERVER-DELL\File Pdf\OPERACIONES\GUIAS_ELECTRONICAS_SUNAT"


# ruta_guias_transporte = os.getenv("PATH_GUIAS_TRANSP", f"{path_base_servidor}OPERACIONES\\GUIAS_ELECTRONICAS_SUNAT")
# ruta_guias_transporte = "//SERVER-DELL/File Pdf/OPERACIONES/GUIAS_ELECTRONICAS_SUNAT"




