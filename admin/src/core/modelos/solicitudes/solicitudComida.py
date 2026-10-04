from sqlalchemy import String, Table, Column, ForeignKey, Enum, UniqueConstraint, Boolean 
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import BaseModel
from src.core.enums.solicitud_enum import CondicionSolicitud

class SolicitudComida(BaseModel):
    __tablename__ = 'solicitud_comida'

    solicitud_id: Mapped[int] = mapped_column(primary_key=True)
    condicion: Mapped[CondicionSolicitud] = mapped_column(Enum(CondicionSolicitud), nullable=False,default=CondicionSolicitud.REGULAR)
    estado: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)  # True si está autorizada, False si está pendiente o rechazada

    pedido_id: Mapped[int] = mapped_column(ForeignKey('pedido.pedido_id'), nullable=False)
    persona_dni: Mapped[str] = mapped_column(String(20), ForeignKey('persona.dni'), nullable=False)
    menu_id: Mapped[int] = mapped_column(ForeignKey('menu.menu_id'), nullable=False)
    tipoMenu_id: Mapped[int] = mapped_column(ForeignKey('tipo_menu.tipo_menu_id'), nullable=False)
    autorizacion_id: Mapped[int] = mapped_column(ForeignKey('autorizacion.autorizacion_id'), nullable=False) # Puede ser nullable porque puede estar pendiente de autorización, pero si se autoriza, debe tener un valor.


    autorizaciones: Mapped["Autorizacion"] = relationship("Autorizacion", back_populates="solicitud")
    pedido: Mapped["Pedido"] = relationship("Pedido", back_populates="solicitudes")
    persona: Mapped["Persona"] = relationship("Persona", back_populates="solicitudes")
    menu: Mapped["Menu"] = relationship("Menu", back_populates="solicitudes")
    tipoMenu: Mapped["TipoMenu"] = relationship("TipoMenu", back_populates="solicitudes")


    # Definimos una restricción única para evitar duplicados en la combinación de pedido_id, persona_dni y tipoMenu_id
    # Ejemplo, que una persona no pueda pedir un desayuno y un almuerzo del mismo tipo de menú en el mismo pedido.
    __table_args__ = (
        UniqueConstraint("pedido_id", "persona_dni", "tipoMenu_id"),
    )
