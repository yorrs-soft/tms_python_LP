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

# PATH_TOKENS=f"{path_base_servidor}TOKENS"

TMS_JWT_SECRET=os.getenv("TMS_JWT_SECRET", "")



