from src.core.database import db
from src.core.modelos.sectores.sector import Sector
from sqlalchemy import or_, select

class SectorService:
    @staticmethod
    def get_sectors( filters=None): #lo de la pagina capaz lo saco porque son pocos sectores
        """obtiene los sectores con el filtro de activo o inactivo"""
        if filters is None:
            filters ={}
        
        consulta =(select(Sector))
        if filters.get("estado") is not None:
            consulta =consulta.where(Sector.estado== filters["estado"])
        return db.session.execute(consulta).scalars().all()


    @staticmethod
    def get_sector_by_id(sector_id):
        """obtiene un sector por su id"""
        return db.session.get(Sector, sector_id)