from flask import Blueprint, request, session, jsonify, render_template, redirect, url_for, flash
from src.core.services.personnelService import PersonnelService
from src.core.services.userService import UserService
from src.core.excepciones.excepciones import AppError
from src.web.handlers.permisos import permission_required
from src.core.validators.padronValidator import validar_dni
from src.core.services import padronService

personnel_bp = Blueprint('personnel', __name__, url_prefix='/api/admin/personnel')

@personnel_bp.route('/', methods=['GET'])
@permission_required('listar_personal')
def index():
    """Lista el personal aplicando paginación, filtros y renderiza la vista."""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 25, type=int)

    if per_page not in [5, 10, 15, 20, 25]:
        per_page = 25
    
    estado = request.args.get('activo')
    activo_val = True if estado is None or estado.lower() == 'true' else (False if estado.lower() == 'false' else None)

    filtros = {
        'dni': request.args.get('dni'),
        'nombre': request.args.get('nombre'),
        'activo': activo_val,
        'tipo_id': request.args.get('tipo_id', type=int),
        'sector_id': request.args.get('sector_id', type=int),
        'sort_by': request.args.get('sort_by', 'nombre'),
        'direction': request.args.get('direction', 'asc')
    }

    user_role = session.get('role')
    user_sector_id = session.get('sector_id')

    resultado = PersonnelService.get_paginated_personnel(
        page=page, per_page=per_page, filters=filtros, user_role=user_role, user_sector_id=user_sector_id
    )

    return render_template(
        'personnel/index.html', 
        personnel=resultado['personnel'], 
        pagination=resultado, 
        sectores=UserService.get_all_sectors(),
        tipos_personal=PersonnelService.get_all_personnel_types(),
        tipos_menu=PersonnelService.get_all_menu_types(),
        current_per_page=per_page
    )

@personnel_bp.route('/new', methods=['POST'])
@permission_required('crear_personal')
def create():
    """Procesa el formulario de registro de un nuevo personal."""
    try:
        PersonnelService.create_person(request.form, user_role=session.get('role'), user_sector_id=session.get('sector_id'))
        success_payload = {"message": "Persona registrada con éxito", "status": 201}
        print(f"[API CONSOLE LOG] 201 Created: {success_payload}")

        flash("Persona registrada con éxito", "success")
        return redirect(url_for('personnel.index'))
    except AppError as e:
        error_payload = {"error": e.mensaje, "status": e.status_code}
        print(f"[API CONSOLE LOG] {e.status_code} Error: {error_payload}")

        flash(e.mensaje, "danger")
        return redirect(url_for('personnel.index'))

@personnel_bp.route('/padron/<string:dni>', methods=['GET'])
@permission_required('crear_personal')
def padron(dni):
    """Nombre y apellido del padrón para completar el alta (personal y usuarios)."""
    dni, errores = validar_dni(dni)
    if errores:
        return jsonify({"error": "DNI inválido", "campos": errores}), 400
    try:
        return jsonify(padronService.buscar_por_dni(dni)), 200
    except AppError as e:
        return jsonify({"error": e.mensaje}), e.status_code

@personnel_bp.route('/<string:dni>/edit', methods=['POST', 'PUT'])
@permission_required('editar_personal')
def update(dni):
    """Actualiza la información de un miembro del personal."""
    try:
        PersonnelService.update_person(dni, request.form, user_role=session.get('role'), user_sector_id=session.get('sector_id'))
        success_payload = {"message": "Personal actualizado correctamente", "status": 200}
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

        flash("Personal actualizado correctamente", "success")
        return redirect(url_for('personnel.index'))
    except AppError as e:
        error_payload = {"error": e.mensaje, "status": e.status_code}
        print(f"[API CONSOLE LOG] {e.status_code} Error: {error_payload}")

        flash(e.mensaje, "danger")
        return redirect(url_for('personnel.index'))

@personnel_bp.route('/<string:dni>/delete', methods=['POST', 'DELETE'])
@permission_required('eliminar_personal')
def delete(dni):
    """Procesa la baja de un registro de personal."""
    try:
        resultado = PersonnelService.delete_or_deactivate_person(dni, user_role=session.get('role'), user_sector_id=session.get('sector_id'))
        
        success_payload = {"message": resultado["message"], "status": 200, "result": resultado}
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

        flash(resultado["message"], "success" if resultado["status"] == "deleted" else "warning")
        return redirect(url_for('personnel.index'))
    except AppError as e:
        error_payload = {"error": e.mensaje, "status": e.status_code}
        print(f"[API CONSOLE LOG] {e.status_code} Error: {error_payload}")

        flash(e.mensaje, "danger")
        return redirect(url_for('personnel.index'))

@personnel_bp.route('/import-preview', methods=['POST'])
@permission_required('importar_personal')
def import_preview():
    """Endpoint para recibir el archivo CSV, analizarlo y retornar un JSON con la previsualización de importación."""
    if 'archivo_csv' not in request.files:
        error_payload = {"error": "No se ha proporcionado ningún archivo.", "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        flash("No se ha seleccionado ningun archivo", "warning")
        return redirect(url_for('personnel.index'))
    
    file = request.files['archivo_csv']
    if file.filename == '':
        error_payload = {"error": "Archivo seleccionado inválido.", "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        flash("Error en el archivo seleccionado.", "warning")
        return redirect(url_for('personnel.index'))

    try:
        analisis = PersonnelService.preview_csv_import(file)
        success_payload = {"analisis": analisis, "status": 200}
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

        return jsonify(analisis), 200
    except ValueError as e:
        error_payload = {"error": str(e), "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        flash({"Error ": str(e)}, "danger")
        return redirect(url_for('personnel.index'))
    except Exception as e:
        error_payload = {"error": "Error interno al procesar el archivo.", "status": 500}
        print(f"[API CONSOLE LOG] 500 Internal Error: {error_payload}")

        flash("Error interno al procesar el archivo", "danger")
        return redirect(url_for('personnel.index'))

@personnel_bp.route('/import-confirm', methods=['POST'])
@permission_required('importar_personal')
def import_confirm():
    """Endpoint que recibe los registros seleccionados por el usuario y efectúa la importación masiva de personal."""
    import json
    data = request.form.get('registros_seleccionados')
    
    if not data:
        error_payload = {"error": "No se seleccionó ningún registro para importar.", "status": 400}
        print(f"[API CONSOLE LOG] 400 Bad Request: {error_payload}")

        flash("No se seleccionó ningún registro para importar.", "warning")
        return redirect(url_for('personnel.index'))

    try:
        registros = json.loads(data)
        user_role = session.get('role')
        user_sector_id = session.get('sector_id')

        importados = PersonnelService.process_confirm_import(registros, user_role=user_role, user_sector_id=user_sector_id)
        
        success_payload = {"message": f"¡Importación exitosa! Se registraron {importados} personas correctamente.", "status": 200}
        print(f"[API CONSOLE LOG] 200 OK: {success_payload}")

        flash(f"¡Importación exitosa! Se registraron {importados} personas correctamente.", "success")
    except Exception as e:
        error_payload = {"error": "Ocurrió un error al procesar la importación masiva.", "status": 500}
        print(f"[API CONSOLE LOG] 500 Internal Error: {error_payload}")

        flash("Ocurrió un error al procesar la importación masiva.", "danger")

    return redirect(url_for('personnel.index'))