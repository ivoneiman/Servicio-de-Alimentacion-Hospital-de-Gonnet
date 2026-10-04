from src.core.database import db
from src.core.modelos.pedidos import pedido
from src.core.modelos.autorizaciones import autorizacion
from src.core.modelos.entregas import entrega
from sqlalchemy import or_

class SummaryService:
    @staticmethod
    def get_paginated_requests(page=1, per_page=25, filters=None):
        """Obtiene un resumen de los pedidos realizados, con filtros opcionales y paginación."""


    @staticmethod
    def get_paginated_authorizations(page=1, per_page=25, filters=None):
        """Obtiene un resumen de las autorizaciones realizadas, con filtros opcionales y paginación."""

    @staticmethod
    def get_paginated_deliveries(page=1, per_page=25, filters=None):
        """Obtiene un resumen de las entregas realizadas, con filtros opcionales y paginación."""
