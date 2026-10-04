from src.core.database import db
from src.core.modelos.users.user import Usuario
from src.core.modelos.users.rol import Rol, rol_permiso
from src.core.modelos.users.permiso import Permiso
from sqlalchemy import select
import bcrypt

class AuthService:

    @staticmethod
    def authenticate(email: str, password: str):
        """Autentica a un usuario verificando correo, estado de habilitación y contraseña."""
        info = select(Usuario).filter_by(email=email)
        user = db.session.scalar(info)

        # verifica si el usuario existe
        if not user:
            raise ValueError("Credenciales inválidas.")                     

        # Verifica si el usuario está deshabilitado / bloqueado
        if not user.habilitado:
            raise ValueError("La cuenta se encuentra deshabilitada.")

        # Verificar contraseña con el hash con la "contrasena" de la BD
        if not bcrypt.checkpw(password.encode('utf-8'), user.contrasena.encode('utf-8')):
            raise ValueError("Credenciales inválidas.")

        return user

    @staticmethod
    def get_session_data(user: Usuario):
        """Prepara los datos esenciales del usuario para guardar en la sesión de Flask."""
        role_name = user.rol.nombre if user.rol else None

        permisos_lista = []
        if user.rol and user.rol.permisos:
            # Recorre la colección de permisos que tiene el rol asignado
            permisos_lista = [p.nombrePermiso for p in user.rol.permisos]

        return {
            "user_id": user.user_id,
            "email": user.email,
            "nombre_completo": user.nombreCompleto,
            "role": role_name,
            "permissions": permisos_lista,
            
            #como no hay columna 'system_admin' en la bd, se evalua segun el rol que tenga el usuario
            "system_admin": True if user.rol and user.rol.nombre == "Administrador" else False      
        }