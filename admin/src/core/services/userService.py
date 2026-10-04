from src.core.database import db
from src.core.modelos.users.user import Usuario  
from src.core.modelos.users.rol import Rol
from src.core.modelos.sectores.sector import Sector
from core.DTOs.user_dto import UserCreateDTO, UserUpdateDTO, UserResponseDTO
import bcrypt
from sqlalchemy import or_, select, func
import math
import re

class UserService:

    @staticmethod
    def get_paginated_users(page=1, per_page=25, filters=None):
        info_users = select(Usuario)

        if filters is None:
            filters = {}

        # Por defecto se listan los usuarios habilitados, para ver los deshabilitados usar el filtro
        if 'habilitado' not in filters or filters['habilitado'] is None:
            filters['habilitado'] = True
        if filters.get('email'):
            info_users = info_users.where(Usuario.email.ilike(f"%{filters['email']}%"))
        if filters.get('nombre'):
            term = f"%{filters['nombre']}%"
            info_users = info_users.where(Usuario.nombreCompleto.ilike(term))
        if filters.get('dni'):
            info_users = info_users.where(Usuario.dni == filters['dni'])
        if filters.get('habilitado') is not None:
            info_users = info_users.where(Usuario.habilitado == filters['habilitado'])
        
        # Filtro por nombre deinfo_users
        role_filter = filters.get('role') or filters.get('role_name')
        if role_filter:
            info_users = info_users.join(Usuario.rol).where(Rol.nombre == role_filter)

        if filters.get('sector_id'):
            info_users = info_users.where(Usuario.sector_id == filters['sector_id'])

        # Se ordena según el campo real del modelo (fechaCreacion)
        sort_by = filters.get('sort_by', 'fechaCreacion')
        direction = filters.get('direction', 'desc')
        
        if sort_by == 'email':
            order_col = Usuario.email
        elif sort_by == 'nombre':                               
            order_col = Usuario.nombreCompleto
        else:
            order_col = Usuario.fechaCreacion                   #por defecto se ordena por orden de creacion

        if direction == 'asc':
            info_users = info_users.order_by(order_col.asc())
        else:
            info_users = info_users.order_by(order_col.desc())

        # Paginación nativa de SQLAlchemy
        total = db.session.scalar(select(func.count()).select_from(info_users.subquery())) or 0
        offset_val = (page - 1) * per_page
        
        stmt_paginated = info_users.offset(offset_val).limit(per_page)
        items = db.session.scalars(stmt_paginated).all()
        
        users_dto = [UserResponseDTO.from_entity(u) for u in items]
        total_pages = math.ceil(total / per_page) if per_page > 0 else 1

        return {
            "total": total,
            "pages": total_pages,
            "current_page": page,
            "users": users_dto
        }

    @staticmethod
    def get_user_by_id(user_id: int):
        """Busca un usuario por su ID."""
        user = db.session.get(Usuario, user_id)
        return UserResponseDTO.from_entity(user) if user else None

    @staticmethod
    def create_user(dto: UserCreateDTO):
        """Crea un usuario validando reglas de negocio, unicidad y hashes."""
        control = db.session.scalar(select(Usuario).filter_by(dni=dto.dni))
        
        if control:
            raise ValueError("El DNI o nombre de usuario ya se encuentra registrado.")
        
        if not dto.role:
            raise ValueError("El rol del usuario es obligatorio.")
        
        # esta validacion esta un poco demas, xq en el front se le da un select de los roles; entonces no puede fallar
        role = db.session.scalar(select(Rol).filter_by(nombre=dto.role))
        if not role:
            raise ValueError(f"El rol '{dto.role}' no existe en el sistema.")

        # valida que si es el jefe de servicio, tiene que tener sector si o si 
        if role.nombre == "Jefe de Servicio" and dto.sector_id is None:
            raise ValueError("El sector es obligatorio para usuarios con rol Jefe de Servicio.")

        # valida que la contraseña tenga ocho caracteres
        if not dto.contrasena or len(dto.contrasena) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres.")
        
        # valida que la contraseña tenga letras y numeros
        if not re.search(r'[A-Za-z]', dto.contrasena) or not re.search(r'\d', dto.contrasena):
            raise ValueError("La contraseña debe contener al menos una letra y un número.")

        # hashea la contraseña que ingreso con Bcrypt
        password = dto.contrasena.encode('utf-8')
        hash_password = bcrypt.hashpw(password, bcrypt.gensalt()).decode('utf-8')

        # instancia la entidad
        new_user = Usuario(
            email=dto.email,
            nombreUsuario=dto.nombreUsuario,
            nombreCompleto=dto.nombreCompleto,
            dni=dto.dni,
            contrasena=hash_password,
            habilitado=dto.habilitado,
            rol_id=role.rol_id,
            sector_id=dto.sector_id if role.nombre == "Jefe de Servicio" else None
        )

        #envia a la BD el usuario nuevo
        db.session.add(new_user)
        db.session.commit()
        
        return UserResponseDTO.from_entity(new_user)

    @staticmethod
    def update_user(user_id: int, dto: UserUpdateDTO):
        user = db.session.get(Usuario, user_id)

        # esta validacion no es muy util, xq para modificar un usuario hay que seleccionarlo.
        # osea siempre va a existir el usuario que se da a update
        #if not user:               
        #  raise ValueError("El usuario que intentas actualizar no existe.")

        if dto.email and dto.email != user.email:
            if db.session.scalar(select(Usuario).filter_by(email=dto.email)):
                raise ValueError("El correo electrónico ya está en uso por otro usuario.")
            user.email = dto.email

        if dto.nombreCompleto: 
            user.nombreCompleto = dto.nombreCompleto
        if dto.nombreUsuario: 
            user.nombreUsuario = dto.nombreUsuario

        if dto.dni and dto.dni != user.dni:
            if db.session.scalar(select(Usuario).filter_by(dni=dto.dni)):
                raise ValueError("El DNI ingresado ya está en uso por otro usuario.")
            user.dni = dto.dni
        
        if dto.contrasena:
            raw_password = dto.contrasena.encode('utf-8')
            user.contrasena = bcrypt.hashpw(raw_password, bcrypt.gensalt()).decode('utf-8')
            
        if dto.habilitado is not None: 
            user.habilitado = dto.habilitado

        if dto.role:
            role_obj = db.session.scalar(select(Rol).filter_by(nombre=dto.role))
            if not role_obj:
                raise ValueError(f"El rol '{dto.role}' no existe en el sistema.")
            user.rol_id = role_obj.rol_id
            
            if role_obj.nombre != "Jefe de Servicio":
                user.sector_id = None

        if dto.sector_id is not None:
            if user.rol and user.rol.nombre == "Jefe de Servicio":
                user.sector_id = dto.sector_id
            else:
                user.sector_id = None

        db.session.commit()
        return UserResponseDTO.from_entity(user)
        
    @staticmethod
    def toggle_user_status(user_id):                # cambia el estado de usuario a "Habilitado" o "Deshabilitado"
        """Bloquea o desbloquea un usuario."""
        user = db.session.get(Usuario, user_id)

        # ademas del validar los permisos en el controlador con el "permissions_required"
        # valida que sea el administrador el unico que puede bloquear o desbloquear
        if getattr(user, 'system_admin', False) or (user.rol and user.rol.nombre == "Administrador"):
            raise ValueError("No se puede bloquear a un usuario Administrador del sistema.")

        #actualiza la variable que indica si esta habilitado o no
        user.habilitado = not user.habilitado
        db.session.commit()
        return UserResponseDTO.from_entity(user)

    @staticmethod
    def delete_user(user_id):
        """Elimina al usuario validando dependencias."""
        user = db.session.get(Usuario, user_id)

        try:
            db.session.delete(user)
            db.session.commit()
            return {"status": "deleted"}
        except Exception:
            db.session.rollback()
            user.habilitado = False
            db.session.commit()
            return {"status": "deactivated"}
    
    @staticmethod
    def get_all_sectors():
        """Obtiene todos los sectores activos para los selectores.""" 
        # para usar en el modal de crear usuario, al momento de seleccionar el sector, esta funcion devuelve todos los sectores
        res = select(Sector).filter_by(activo=True).order_by(Sector.nombre.asc())
        return db.session.scalars(res).all()