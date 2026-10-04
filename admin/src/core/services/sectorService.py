from src.core.database import db
from src.core.modelos.sectores import sector
from sqlalchemy import or_

class SectorService:
    @staticmethod
    def get_paginated_sectors(page=1, per_page=25, filters=None): #lo de la pagina capaz lo saco porque son pocos sectores
        """obtiene los sectores con el filtro de activo o inactivo"""
        

    @staticmethod
    def get_sector_by_id(sector_id):
        """obtiene un sector por su id"""
        