from flask import Blueprint, render_template, request,jsonify, redirect, url_for, flash, session
from src.web.handlers.permisos import permission_required
from src.core.services import sectorService

sector_bp = Blueprint('sector', __name__, url_prefix='/api/sectors')

@sector_bp.route('/', methods=['GET'])
@permission_required('list_sectors') 
def index():
    """obtener el listado de sectores"""
    estado =request.args.get('estado', 'activo').strip().lower()  # Por defecto muestra los activos
    if estado == 'todos': #Por defecto muestra los activos
        estado_bool = None
    else:
        estado_bool = True

    filters = {
        "estado": estado_bool
    }
    result = sectorService.get_sectors(filters=filters)
    #return render_template

@sector_bp.route('/<int:sector_id>', methods=['GET'])
@permission_required('view_sector')  
def get_sector(sector_id):
    """obtener un sector específico"""
    resultado = sectorService.get_sector_by_id(sector_id)
    if resultado is None:
        return jsonify({"error": "Sector no encontrado"}), 404
   #return render_template
