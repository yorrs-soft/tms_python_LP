
from fastapi import  FastAPI, Request
from fastapi.responses import JSONResponse
from mysql.connector import Error

from app.api.operaciones.excepciones import OperacionesError
from app.api.operaciones.router import router as router_operaciones

app = FastAPI(title="Gestión TMS")

# -- Incluimos las rutas ---
app.include_router(router_operaciones)


@app.get("/")
def home():
    return {"message": "probando..."}


@app.exception_handler(Error)
async def manejar_error_bd(request: Request, exc: Error):
    return JSONResponse(
        status_code=500,
        content={"detail": f"Error de base de datos: {exc.msg}"}
    )


















# @app.exception_handler(OperacionesError)
# async def operacion_exception_handler(request: Request, exc: OperacionesError):
#     return JSONResponse(
#         status_code=400,
#         content={"detail": str(exc)}
#     )