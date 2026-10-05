from src.core.database import db
from src.core.modelos.pedidos import pedido
from src.core.modelos.solicitudes import solicitudComida
from src.core.modelos.solicitudes import menu
from src.core.modelos.autorizaciones import autorizacion
from src.core.modelos.entregas import entrega
from sqlalchemy import or_, select, func

class SummaryService:
    @staticmethod
    def get_requests_summary(agrupamiento=None, filters=None):
        """Obtiene un resumen de los pedidos realizados con los filtros """
        #mapeo los posibles agrupamientos a las columnas que le corresponden
        mapa_agrupamiento = {
            "sector": pedido.sector_id,
            "tipo_comida": menu.tipocomida,
            "tipo_menu": solicitudComida.tipoMenu_id,
            "dia": func.date_trunc('date',pedido.fecha),
            "mes": func.date_trunc('month',pedido.fecha),
            "semana": func.date_trunc('week',pedido.fecha),
        }
        #si no se agrupo por nada, pongo que se agrupe por sector por defecto
        columna_agrupamiento = mapa_agrupamiento.get(agrupamiento,pedido.sector_id)
        consulta = (
            select(columna_agrupamiento, func.count(solicitudComida.solicitud_id).label('total_solicitudes')) 
            .join(solicitudComida, pedido.pedido_id == solicitudComida.pedido_id)
            .join(menu, solicitudComida.menu_id == menu.menu_id)
        )

        if filters is None:
            filters = {}

        #aplica los filtros que se pasan, si existe se une a la consulta como and
        if filters.get("fecha_desde"):
            consulta = consulta.where(pedido.fecha >= filters["fecha_desde"])
        if filters.get("fecha_hasta"):
            consulta = consulta.where(pedido.fecha <= filters["fecha_hasta"])
        if filters.get("sector"):
            consulta = consulta.where(pedido.sector_id== filters["sector"])
        if filters.get("tipo_comida"):
            consulta = consulta.where(menu.tipocomida== filters["tipo_comida"])
        if filters.get("estado"):
            consulta = consulta.where(solicitudComida.estado== filters["estado"])
        if filters.get("tipo_menu"):
            consulta = consulta.where(solicitudComida.tipoMenu_id== filters["tipo_menu"])
        consulta= consulta.group_by(columna_agrupamiento)
        return db.session.execute(consulta).all()
        
    @staticmethod
    def get_authorizations_summary(agrupamiento=None, filters=None):
        """Obtiene un resumen de las autorizaciones realizadas, con filtros"""

    @staticmethod
    def get_deliveries_summary(agrupamiento=None, filters=None):
        """Obtiene un resumen de las entregas realizadas, con filtros """
