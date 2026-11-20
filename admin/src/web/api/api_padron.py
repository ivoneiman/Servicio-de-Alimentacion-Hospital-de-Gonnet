""" API de consulta al padrón de ARCA por DNI (ayuda para cargar el personal)"""
from http import HTTPStatus

from flask import Blueprint, jsonify

from src.core.validators.padronValidator import validar_dni
from src.core.excepciones.excepciones import ValidationError
from src.core.services import padronService
from src.web.api.decorators import permission_required, token_required
from src.web.handlers.api_errors import registrar_errores_api

padron_api_bp = Blueprint("padron_api", __name__, url_prefix="/api/padron") 
registrar_errores_api(padron_api_bp)

@padron_api_bp.get("/<dni>")
@token_required
@permission_required("crear_personal")
def buscar(dni):
    """Devuelve nombre y apellido de la persona con ese DNI"""
    
    dni, errores = validar_dni(dni)
    if errores:
        raise ValidationError("DNI Inválido", campos= errores) #ponemos campos=errores en vez de errores porque asi lo espera el manejador de errores de la API

    return jsonify(padronService.buscar_por_dni(dni)), HTTPStatus.OK