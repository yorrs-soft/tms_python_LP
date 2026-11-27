# Modulos/Herramientas/auditoria/servicio_auditoria.py

from Modulos.Herramientas.auditoria.auditoria_dao import AuditoriaDAO
from generales.toolsutils.users_information import UsersInformation

class ServicioAuditoria:
    """Registro centralizado de auditoría. Usa su propia conexión."""

    @staticmethod
    def registrar(modulo, accion, tabla, registro_id, descripcion='-'):
        try:
            usuario = UsersInformation().users_Activo()

            dao = AuditoriaDAO()
            param = (usuario, modulo, accion, tabla, str(registro_id), descripcion)
            ok = dao.guardar_auditoria(param)
            dao.fin_conexion()
            return ok

        except Exception as e:
            # La auditoría nunca debe romper la operación principal
            print(f"[AUDITORÍA] Error al registrar: {e}")
            return False


    # @staticmethod
    # def registrar_actual():
    #     """Atajo que toma el usuario activo automáticamente."""
        
    #     usuario = UsersInformation().users_Activo()
    #     def _wrapper(modulo, accion, tabla, registro_id, descripcion='-'):
    #         return ServicioAuditoria.registrar(
    #             usuario, modulo, accion, tabla, registro_id, descripcion
    #         )
    #     return _wrapper