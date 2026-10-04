from sqlalchemy import String, Table, Column, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel

# Tabla para la relación N a N entre roles y permisos
rol_permiso = Table(
    'rol_permiso',
    BaseModel.metadata,
    Column('rol_id', ForeignKey('rol.rol_id'), primary_key=True),
    Column('permiso_id', ForeignKey('permiso.permiso_id'), primary_key=True),
    extend_existing=True 
)


class Rol(BaseModel):
    __tablename__ = 'rol'

    rol_id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    
    usuarios: Mapped[list["Usuario"]] = relationship("Usuario", back_populates="rol")
    permisos: Mapped[list["Permiso"]] = relationship("Permiso", secondary=rol_permiso, back_populates="roles")


