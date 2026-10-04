from sqlalchemy import String, ForeignKey, Boolean, DateTime, func
from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel

class Persona(BaseModel):
    __tablename__ = 'persona'

    dni: Mapped[str] = mapped_column(String(20), primary_key=True) # El DNI es la clave primaria 
    nombreCompleto: Mapped[str] = mapped_column(String(100), nullable=False)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    fechaCreacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    ultimaModificacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
    tipo_id: Mapped[int] = mapped_column(ForeignKey('tipo_persona.tipo_persona_id'), nullable=False)
    sector_id: Mapped[int | None] = mapped_column(ForeignKey('sector.sector_id'), nullable=True)
    tipoMenu_id: Mapped[int] = mapped_column(ForeignKey('tipo_menu.tipo_menu_id'), nullable=False)

    solicitudes: Mapped[list["SolicitudComida"]] = relationship("SolicitudComida", back_populates="persona")
    tipo: Mapped["TipoPersona"] = relationship("TipoPersona", back_populates="personas")
    sector: Mapped['Sector | None'] = relationship("Sector", back_populates="personas")
    entregas: Mapped[list["Entrega"]] = relationship("Entrega", back_populates="persona")
    tipoMenu: Mapped["TipoMenu"] = relationship("TipoMenu", back_populates="personas")