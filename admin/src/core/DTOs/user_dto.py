from dataclasses import dataclass
from typing import Optional, List

@dataclass
class UserCreateDTO:
    email: str
    nombreUsuario: str
    nombreCompleto: str
    dni: str
    contrasena: str
    role: str
    sector_id: Optional[int] = None
    habilitado: bool = True

    @staticmethod
    def from_dict(data: dict):
        return UserCreateDTO(
            email=data.get('email'),
            nombreUsuario=data.get('nombreUsuario'),
            nombreCompleto=data.get('nombreCompleto'),
            dni=data.get('dni'),
            contrasena=data.get('contrasena'),
            role=data.get('role'),
            sector_id=data.get('sector_id'),
            habilitado=data.get('habilitado', True)
        )

@dataclass
class UserUpdateDTO:
    email: Optional[str] = None
    nombreUsuario: Optional[str] = None
    nombreCompleto: Optional[str] = None
    dni: Optional[str] = None
    contrasena: Optional[str] = None
    habilitado: Optional[bool] = None
    role: Optional[str] = None
    sector_id: Optional[int] = None

    @staticmethod
    def from_dict(data: dict):
        return UserUpdateDTO(
            email=data.get('email'),
            nombreUsuario=data.get('nombreUsuario'),
            nombreCompleto=data.get('nombreCompleto'),
            dni=data.get('dni'),
            contrasena=data.get('contrasena'),
            habilitado=data.get('habilitado'),
            role=data.get('role'),
            sector_id=data.get('sector_id')
        )

@dataclass
class UserResponseDTO:
    id: int
    email: str
    nombreUsuario: str
    nombreCompleto: str
    dni: str
    habilitado: bool
    role_name: str
    sector_id: Optional[int] = None
    fechaCreacion: Optional[str] = None

    @staticmethod
    def from_entity(user) -> 'UserResponseDTO':
        role_name_val = user.rol.nombre if hasattr(user, 'rol') and user.rol else None
        return UserResponseDTO(
            id=user.user_id,
            email=user.email,
            nombreUsuario=user.nombreUsuario,
            nombreCompleto=user.nombreCompleto,
            dni=user.dni,
            habilitado=user.habilitado,
            role_name=role_name_val,
            sector_id=getattr(user, 'sector_id', None),
            fechaCreacion=user.fechaCreacion.isoformat() if hasattr(user, 'fechaCreacion') and user.fechaCreacion else None
        )