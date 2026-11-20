""" Consulta de datos al padrón ARCA, para ayudar a cargar el personal. """
from datetime import datetime, timedelta, timezone

import requests
from flask import current_app

from src.core.excepciones.excepciones import ServicioExternoError, NotFoundError

BASE_URL = "https://app.afipsdk.com/api/v1/afip"
WSID = "ws_sr_padron_a13"
TIMEOUT = 8  # segundos para cargar el tercero, si no error

# caché del token y sign de arca (duran horas)

_credenciales = {"token": None, "sign": None, "expira": None}

def _post(ruta, cuerpo):
    """ Post a AFIP SDK con timoout, traduce cualquier falla del tercero a ServicioExternoError. """
    cfg = current_app.config
    try:
        resp = requests.post(
            f"{BASE_URL}/{ruta}",
            json=cuerpo,
            headers={"Authorization": f"Bearer {cfg['AFIPSDK_TOKEN']}"},
            timeout=TIMEOUT,
        )
    except requests.RequestException as e:  
        current_app.logger.warning("Padrón: sin respuesta de AFIP SDK (%s)", e)
        raise ServicioExternoError("No se pudo consultar al padrón; completá los datos manualmente.")

    if resp.status_code >= 400:
        current_app.logger.warning("Padron: AFIP SDK respondió con %s: %s", resp.status_code, resp.text)
        raise ServicioExternoError("No se pudo consultar al padrón; completá los datos manualmente.")

    return resp.json()


def _ambiente():
    """dev o prod segun PADRON_MODO."""
    return "prod" if current_app.config["PADRON_MODO"] == "prod" else "dev"

def _autorizar():
    """Devuelve el token y el sign de ARCA, pidiéndolos solo si no hay o están por vencer."""
    ahora = datetime.now(timezone.utc)
    
    if _credenciales["token"] and _credenciales["expira"] > ahora + timedelta(minutes=5): #si faltan más de 5 minutos para que caduque, lo usamos
        return _credenciales["token"], _credenciales["sign"]

    datos = _post("auth", {
        "environment": _ambiente(),
        "tax_id": current_app.config["PADRON_CUIT"],
        "wsid": WSID,
    })

    _credenciales["token"] = datos["token"]
    _credenciales["sign"] = datos["sign"]

    #expiration viene como fecha iso, si no se puede leer se pide de nuevo la prox.
    try:
        _credenciales["expira"] = datetime.fromisoformat(datos["expiration"])
    except (KeyError, ValueError):
        _credenciales["expira"] = None

    return _credenciales["token"], _credenciales["sign"]

def _consultar(metodo, params):
    """Llama a un método del padrón con las credenciales vigentes. """
    token, sign = _autorizar()
    return _post("requests", {
        "environment": _ambiente(),
        "tax_id": current_app.config["PADRON_CUIT"],
        "wsid": WSID,
        "params": {"token": token, "sign": sign, "cuitRepresentada": current_app.config["PADRON_CUIT"], **params}, ## esto es lo que pide el padrón, cuitRepresentada = CUIT de la empresa que consulta
    })

def buscar_por_dni(dni):
    """ Devuelve {"dni", "nombre", "apellido"} de la persona con ese dni 
    Lanza NotFoundError si no se encuentra, ServicioExternoError si falla el tercero. """
    modo = current_app.config["PADRON_MODO"] 

    if modo == "off":
        raise ServicioExternoError("La consulta al padrón no está habilitada. Completá los datos manualmente.")

    if modo == "dev":
        # en dev, si el dni es 12345678 devuelve un resultado de prueba, sino NotFoundError
        if dni == "12345678":
            return {"dni": "12345678", "nombre": "Juan", "apellido": "Pérez"}
        else:
            raise NotFoundError("No se encontró la persona en el padrón (modo dev).")

    #modo prod, llamamos al padrón real
    #1. DNI -> CUIT
    #aca consultamos el cuit para luego buscar la persona por cuit
    lista = _consultar("getIdPersonaListByDocumento", {"documento": int(dni)}) # obtengo la lista de cuit asociados al dni
    cuits = (lista.get("idPersonaListReturn") or {}).get("idPersona") or []

    if not cuits: #si no hay cuit asociados al dni, no se encuentra la persona
        raise NotFoundError("No se encontró la persona en el padrón.")

    cuit = cuits[0] if isinstance(cuits, list) else cuits  # tomo el primer cuit asociado al dni SIEMPRE lo dice la doc de la API. Is instance para que no rompa si es un solo cuit (devuelve un dict en vez de una lista)

    #2. CUIT -> datos de la persona
    datos = _consultar("getPersona", {"idPersona": cuit}) # obtengo los datos de la persona por cuit
    persona = (datos.get("personaReturn") or {}).get("persona") or {} # obtengo el dict de la persona

    if not persona: #si no hay datos de la persona, no se encuentra la persona
        raise NotFoundError("No se encontró la persona en el padrón.")

    #devolvemos SOLO lo necesario
    return {
        "dni": dni,
        "nombre": (persona.get("nombre") or "").title(), # el or "" es porque a veces el padrón devuelve None y eso rompe el title()
        "apellido": (persona.get("apellido") or "").title(), # y el title es para que quede bien capitalizado
    }

# - **Timeout:** si ARCA tarda, nuestro servidor no queda colgado.
# - **Caché del token:** pedir autorización en cada consulta sería lento y ARCA lo limita.
# - **Traducción de errores:** el resto del sistema no sabe nada de `requests` ni de Afip SDK; solo ve `NotFoundError` o `ServicioExternoError`.
# - **Minimización:** el padrón trae más datos (domicilio, etc.); devolvemos solo nombre y apellido.
# - **`.title()`:** el padrón suele devolver todo en mayúsculas ("PEREZ" → "Perez").