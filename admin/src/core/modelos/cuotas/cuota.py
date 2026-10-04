from datetime import datetime
from sqlalchemy import DateTime, String, func, ForeignKey, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from src.core.database import BaseModel


class Cuota(BaseModel):
    __tablename__ = 'cuota'

    cuota_id: Mapped[int] = mapped_column(primary_key=True)
    cupo_maximo: Mapped[int] = mapped_column(nullable=False)
    tipoComida: Mapped[str] = mapped_column(String(50), nullable=False)
    fechaCreacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    ultimaModificacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
    sector_id: Mapped[int] = mapped_column(ForeignKey('sector.sector_id'), nullable=False)
    
    sector: Mapped["Sector"] = relationship("Sector", back_populates="cuotas")

    # valida que el sector_id y tipoComida sea unico en la BD
    __table_args__ = (
        UniqueConstraint('sector_id', 'tipoComida', name='uq_sector_tipo_comida'),
    )

    # valida que el cupo maximo sea mayor a cero
    @validates('cupo_maximo')
    def validar_cupo(self, key, value):
        if value is None or value <= 0:
            raise ValueError("El cupo máximo debe ser mayor a 0.")
        return value