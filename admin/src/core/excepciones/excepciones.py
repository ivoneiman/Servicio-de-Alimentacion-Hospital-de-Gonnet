"""Excepciones de dominio de la aplicación. Cada una sabe qué código HTTP le corresponde."""
from http import HTTPStatus


class AppError(ValueError):
    """Base de todas las excepciones de la aplicación.

    Hereda de ValueError de forma transitoria, para que los controladores que todavía atrapan
    ValueError sigan funcionando mientras se migran los módulos. Cuando ninguno lo use, vuelve a
    heredar de Exception.
    """

    status_code = HTTPStatus.INTERNAL_SERVER_ERROR

    def __init__(self, mensaje: str, campos: dict | None = None, detalle: dict | None = None):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.campos = campos or {}     # errores por campo: {"nombre": "Debe ingresar un nombre"}
        self.detalle = detalle or {}   # datos extra para el front: {"fechas": [...]}


class ValidationError(AppError):
    """Los datos recibidos son inválidos (400)."""
    status_code = HTTPStatus.BAD_REQUEST


class UnauthorizedError(AppError):
    """Falta el token, es inválido o venció (401)."""
    status_code = HTTPStatus.UNAUTHORIZED


class ForbiddenError(AppError):
    """El usuario no tiene permiso o el recurso es de otro sector (403)."""
    status_code = HTTPStatus.FORBIDDEN


class NotFoundError(AppError):
    """El recurso pedido no existe (404)."""
    status_code = HTTPStatus.NOT_FOUND


class ConflictError(AppError):
    """El estado actual no permite la operación (409)."""
    status_code = HTTPStatus.CONFLICT

class ServicioExternoError(AppError):
    """Error de un servicio externo (502)."""
    status_code = HTTPStatus.BAD_GATEWAY