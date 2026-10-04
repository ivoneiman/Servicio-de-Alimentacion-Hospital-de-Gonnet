from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel
from src.core.modelos.users.rol import rol_permiso

class Permiso(BaseModel):
    __tablename__ = 'permiso'

    permiso_id: Mapped[int] = mapped_column(primary_key=True)
    nombrePermiso: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    
    roles: Mapped[list["Rol"]] = relationship("Rol", secondary=rol_permiso, back_populates="permisos")