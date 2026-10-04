from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from src.core.services import userService


summary_bp = Blueprint('summary', __name__, url_prefix='/api/summaries')

@summary_bp.route('/requests', method=['GET'])
def list_requests():
    """obtener el resumen de pedidos de solicitudes de comida"""
    pass

@summary_bp.route('/authorizations', method=['GET'])
def list_authorizations():
    """obtener el resumen de autorizaciones"""
    pass

@summary_bp.route('/deliveries', method=['GET'])
def list_deliveries():
    """obtener el resumen de entregas"""
    pass


