from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from src.core.services import userService
from src.core.services import summaryService


summary_bp = Blueprint('summary', __name__, url_prefix='/api/summaries')

@summary_bp.route('/requests', methods=['GET'])
def list_requests():
    """obtener el resumen de pedidos de solicitudes de comida"""
    agrupamiento = request.args.get('agrupamiento')
    
    usuario_id = session.get('usuario_id')

    usuario=userService.get_user_by_id(usuario_id)
    if not usuario:
        flash("Usuario no encontrado", "error")
        return redirect(url_for('auth.login'))
    
    if usuario.rol.nombreRol == "Jefe de servicio": # verificación para restriccion de sector
        sector=usuario.sector_id
    else:
        sector= request.args.get('sector')
    

    filters={
        "fecha_desde": request.args.get('fecha_desde'),
        "fecha_hasta": request.args.get('fecha_hasta'),
        "sector": sector,
        "tipo_comida": request.args.get('tipo_comida'),
        "estado": request.args.get('estado'),
        "tipo_menu": request.args.get('tipo_menu'),
    }

    result = summaryService.get_requests_summary(agrupamiento=agrupamiento, filters=filters)

    return render_template('requests_list.html', requests=result) #acordarme de arreglar

@summary_bp.route('/authorizations', methods=['GET'])
def list_authorizations():
    """obtener el resumen de autorizaciones"""

@summary_bp.route('/deliveries', methods=['GET'])
def list_deliveries():
    """obtener el resumen de entregas"""


