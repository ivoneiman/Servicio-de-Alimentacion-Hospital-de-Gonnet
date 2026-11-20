""" validaciones de la consulta al padron"""
import re 

__DNI = re.compile(r"^\d{7,8}$") #esto lo que hace es validar que el dni sea un numero de 7 u 8 digitos, sin puntos ni espacios ni letras

def validar_dni(valor):
    """Devuelve (dni, errores) con el mismo formato que el resto de los validators"""
   
    dni = (valor or "").strip() #si es None lo convertimos a str vacio, y le sacamos espacios al principio y al final
   
    if not __DNI.match(dni):
        return None, {"dni": "El DNI debe ser un número de 7 u 8 dígitos, sin puntos ni espacios ni letras."}

    return dni, {}