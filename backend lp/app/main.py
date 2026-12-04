
from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from mysql.connector import Error

from app.api.auth.router import router as router_auth
from app.api.auth.security import get_current_user_id

from app.api.operaciones.router import router as router_operaciones
# from app.api.operaciones.guias.router import router as router_guias
from app.api.clientes.router import router as router_clientes
from app.api.unidades.router import router as router_unidades
from app.api.finanzas.router import router as router_finanzas
from app.api.conductores.router import router as router_conductores

app = FastAPI(title="Gestión TMS")

# -- Incluimos las rutas ---
app.include_router(router_auth)
sesion_requerida = [Depends(get_current_user_id)]
# app.include_router(router_operaciones, dependencies=sesion_requerida)
app.include_router(router_operaciones)
app.include_router(router_clientes)
app.include_router(router_unidades)
app.include_router(router_finanzas)
app.include_router(router_conductores)


@app.get("/")
def home():
    return {"message": "probando..."}


@app.exception_handler(Error)
async def manejar_error_bd(request: Request, exc: Error):
    return JSONResponse(
        status_code=500,
        content={"detail": f"Error de base de datos: {exc.msg}"}
    )




