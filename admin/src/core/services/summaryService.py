from src.core.database import db
from src.core.modelos.pedidos import pedido
from src.core.modelos.autorizaciones import autorizacion
from src.core.modelos.entregas import entrega
from sqlalchemy import or_

class SummaryService:
    @staticmethod
    def get_requests_summary(agrupamiento=None, filters=None):
        """Obtiene un resumen de los pedidos realizados con los filtros """


    @staticmethod
    def get_authorizations_summary(agrupamiento=None, filters=None):
        """Obtiene un resumen de las autorizaciones realizadas, con filtros"""

    @staticmethod
    def get_deliveries_summary(agrupamiento=None, filters=None):
        """Obtiene un resumen de las entregas realizadas, con filtros """
