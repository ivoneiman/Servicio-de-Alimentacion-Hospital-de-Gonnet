from src.core.database import db
from src.core.modelos.pedidos.pedido import Pedido
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
from src.core.modelos.solicitudes.menu import Menu
from src.core.modelos.autorizaciones.autorizacion import Autorizacion
from src.core.modelos.entregas.entrega import Entrega
from sqlalchemy import or_, select, func

class SummaryService:
    @staticmethod
    def get_requests_summary(agrupamiento=None, filters=None):
        """Obtiene un resumen de los pedidos realizados con los filtros """
        if filters is None:
            filters = {}

        #mapeo los posibles agrupamientos a las columnas que le corresponden
        mapa_agrupamiento = {
            "sector": Pedido.sector_id,
            "tipo_comida": Menu.tipoComida,
            "tipo_menu": SolicitudComida.tipoMenu_id,
            "dia": func.date_trunc('day',Autorizacion.fechahora),
            "mes": func.date_trunc('month',Autorizacion.fechahora),
            "semana": func.date_trunc('week',Autorizacion.fechahora),
        }
        #si no se agrupo por nada, pongo que se agrupe por sector por defecto
        columna_agrupamiento = mapa_agrupamiento.get(agrupamiento,Pedido.sector_id)
        consulta = (
            select(columna_agrupamiento.label('grupo'), func.count(SolicitudComida.solicitud_id).label('total_solicitudes')) 
            .join(SolicitudComida, Pedido.pedido_id == SolicitudComida.pedido_id)
            .join(Menu, SolicitudComida.menu_id == Menu.menu_id)
        )

        #aplica los filtros que se pasan, si existe se une a la consulta como and
        if filters.get("fecha_desde"):
            consulta = consulta.where(Pedido.Fecha >= filters["fecha_desde"])
        if filters.get("fecha_hasta"):
            consulta = consulta.where(Pedido.Fecha <= filters["fecha_hasta"])
        if filters.get("sector"):
            consulta = consulta.where(Pedido.sector_id== filters["sector"])
        if filters.get("tipo_comida"):
            consulta = consulta.where(Menu.tipoComida== filters["tipo_comida"])
        if filters.get("estado") is not None and filters["estado"] != "":
            estado_bool= str(filters["estado"]).lower() in ("true","1")
            consulta = consulta.where(SolicitudComida.estado== estado_bool)
        if filters.get("tipo_menu"):
            consulta = consulta.where(SolicitudComida.tipoMenu_id== filters["tipo_menu"])
        consulta= consulta.group_by(columna_agrupamiento)
        return db.session.execute(consulta).all()
        
    @staticmethod
    def get_authorizations_summary(agrupamiento=None, filters=None):
        """Obtiene un resumen de las autorizaciones realizadas, con filtros"""
        if filters is None:
            filters = {}

        mapa_agrupamiento = {
            "sector": Pedido.sector_id,
            "tipo_comida": Menu.tipoComida,
            "tipo_menu": SolicitudComida.tipoMenu_id,
            "dia": func.date_trunc('day', Pedido.Fecha),
            "mes": func.date_trunc('month', Pedido.Fecha),
            "semana": func.date_trunc('week', Pedido.Fecha),
        }
        columna_agrupamiento = mapa_agrupamiento.get(agrupamiento, Pedido.sector_id)

        total_pedidos=func.count(SolicitudComida.solicitud_id).label('total_pedidos')
        total_autorizados=func.count(Autorizacion.autorizacion_id).label('total_autorizados')
        diferencia=(func.count(SolicitudComida.solicitud_id) - func.count(Autorizacion.autorizacion_id)).label('diferencia')
        consulta = (
            select(columna_agrupamiento.label('grupo'), total_pedidos, total_autorizados, diferencia)
            .select_from(SolicitudComida)
            .outerjoin(Autorizacion, SolicitudComida.autorizacion_id == Autorizacion.autorizacion_id) #outerjoin para no ignorar los pedidos sin autorizacion
            .join(Pedido, SolicitudComida.pedido_id == Pedido.pedido_id)
            .join(Menu, SolicitudComida.menu_id == Menu.menu_id)
        ) #aca ver lo de como se relaciona solicitud con autorizacion

        if filters.get("fecha_desde"):
            consulta = consulta.where(Pedido.Fecha >= filters["fecha_desde"])
        if filters.get("fecha_hasta"):
            consulta = consulta.where(Pedido.Fecha <= filters["fecha_hasta"])
        if filters.get("sector"):
            consulta = consulta.where(Pedido.sector_id== filters["sector"])
        if filters.get("tipo_comida"):
            consulta = consulta.where(Menu.tipoComida== filters["tipo_comida"])
        if filters.get("estado") is not None and filters["estado"] != "":
            estado_bool= str(filters["estado"]).lower() in ("true","1")
            consulta = consulta.where(SolicitudComida.estado== estado_bool)
        if filters.get("tipo_menu"):
            consulta = consulta.where(SolicitudComida.tipoMenu_id== filters["tipo_menu"])
        consulta= consulta.group_by(columna_agrupamiento)
        return db.session.execute(consulta).all()
    @staticmethod
    def get_deliveries_summary(agrupamiento=None, filters=None):
        """Obtiene un resumen de las entregas realizadas, con filtros """
        if filters is None:
            filters = {}

        mapa_agrupamiento = {
            "sector": Pedido.sector_id,
            "tipo_comida": Menu.tipoComida,
            "tipo_menu": SolicitudComida.tipoMenu_id,
            "dia": func.date_trunc('day', Autorizacion.fechahora), #por cual fecha se quiere agrupar? Autorizacion o entrega?
            "mes": func.date_trunc('month', Autorizacion.fechahora),
            "semana": func.date_trunc('week', Autorizacion.fechahora),
        }
        columna_agrupamiento = mapa_agrupamiento.get(agrupamiento, Pedido.sector_id)

        total_entregas=func.count(func.distinct(Entrega.entrega_id)).label('total_entregas')
        total_autorizados=func.count(func.distinct(Autorizacion.autorizacion_id)).label('total_autorizados')
        diferencia=(func.count(func.distinct(Autorizacion.autorizacion_id)) - func.count(func.distinct(Entrega.entrega_id))).label('diferencia')

        consulta = (
            select(columna_agrupamiento.label('grupo'),total_autorizados,total_entregas,diferencia)
            .select_from(Autorizacion)
            .outerjoin(Entrega, Autorizacion.autorizacion_id == Entrega.autorizacion_id) 
            .join(SolicitudComida, SolicitudComida.solicitud_id == Autorizacion.solicitud_id)
            .join(Pedido, SolicitudComida.pedido_id == Pedido.pedido_id)
            .join(Menu, SolicitudComida.menu_id == Menu.menu_id)
            #.where(Autorizacion.resultado == True) --> puedo poner este filtro, pq rechazadas no tienen entrega 
        ) #ver relacion de solicitud con autorizacion

        if filters.get("fecha_desde"):
            consulta = consulta.where(Autorizacion.fechahora >= filters["fecha_desde"])
        if filters.get("fecha_hasta"):
            consulta = consulta.where(Autorizacion.fechahora <= filters["fecha_hasta"])
        if filters.get("sector"):
            consulta = consulta.where(Pedido.sector_id== filters["sector"])
        if filters.get("tipo_comida"):
            consulta = consulta.where(Menu.tipoComida== filters["tipo_comida"])
        if filters.get("estado") is not None and filters["estado"] != "": #aca es necesario filtrar por estado? si ya se autorizaron
            estado_bool= str(filters["estado"]).lower() in ("true","1")
            consulta = consulta.where(SolicitudComida.estado== estado_bool)
        if filters.get("tipo_menu"):
            consulta = consulta.where(SolicitudComida.tipoMenu_id== filters["tipo_menu"])

        consulta= consulta.group_by(columna_agrupamiento)
        return db.session.execute(consulta).all()
