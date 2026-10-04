from flask import Blueprint, request, session, jsonify, render_template, redirect, url_for, flash
from dataclasses import asdict
from src.core.services.userService import UserService
from src.core.DTOs.user_dto import UserCreateDTO, UserUpdateDTO
from src.web.handlers.permisos import permission_required

personnel_bp = Blueprint('personnel', __name__, url_prefix='/api/admin/users')

@personnel_bp.route('/', methods=['GET'])
@permission_required('gestionar_usuarios')                  #usamos el decorador que valida si el usuario logueado tiene ese permiso
def index():
    page = request.args.get('page', 1, type=int)
    
    estado = request.args.get('enabled')
    enabled_val = True
    if estado is not None:
        if estado.lower() == 'false': enabled_val = False
        elif estado.lower() == 'true': enabled_val = True
        else: enabled_val = None

    filtros = {
        'email': request.args.get('email'),
        'nombre': request.args.get('nombre'),
        'dni': request.args.get('dni'),
        'habilitado': enabled_val,
        'role': request.args.get('role'),
        'sector_id': request.args.get('sector_id', type=int),
        'sort_by': request.args.get('sort_by', 'fechaCreacion'),
        'direction': request.args.get('direction', 'desc')
    }

    # sigue las reglas de negocio, con 25 por pagina, y con los filtros pedidos
    resultado = UserService.get_paginated_users(page=page, per_page=25, filters=filtros)
    # guarda los sectores que esten almacenados para usarlos en el select del front en el modal de crear usuario
    sectores = UserService.get_all_sectors()

    # renderiza la pagina html de manejo de usuarios, es decir todo el CRUD
    return render_template('users/index.html', usuarios=resultado['users'], pagination=resultado, sectores=sectores)
    
    # lo dejo comentado para la siguiente etapa que usamos el front independiente con VUE.JS 
    # entonces deberiamos devolver un JSON en lugar de renderizar el HTML 
    # return jsonify({
    #     "total": resultado["total"],
    #     "pages": resultado["pages"],
    #     "current_page": resultado["current_page"],
    #     "users": [asdict(u) for u in resultado["users"]]
    # }), 200

@personnel_bp.route('/<int:user_id>', methods=['GET'])
@permission_required('gestionar_usuarios')
def get_personnel(user_id):

    user_dto = UserService.get_user_by_id(user_id)
    if not user_dto:
        return jsonify({"error": "Usuario no encontrado."}), 404        

    return jsonify(asdict(user_dto)), 200

@personnel_bp.route('/new-user', methods=['POST'])
@permission_required('gestionar_usuarios')
def create():   
    # en la prox etapa seria: info_user = request.get_json(silent=True)     
    info_user =  request.form
    try:
        create_dto = UserCreateDTO.from_dict(info_user)
        new_user_dto = UserService.create_user(create_dto)  #se retorna el dto, que en este caso no se usa

        # redirige a la pantalla de gestion de usuario
        return redirect(url_for('personnel.index'))
        
        #return jsonify({
        #    "message": "Usuario creado con éxito",
        #    "user": asdict(new_user_dto)
        #}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Error interno al crear el usuario."}), 500        #mejorar las alertas

@personnel_bp.route('/<int:user_id>/edit', methods=['POST', 'PUT'])
@permission_required('gestionar_usuarios')
def update(user_id):
    # en la prox etapa seria: info_user = request.get_json(silent=True)     
    info_user =  request.form

    try:
        update_dto = UserUpdateDTO.from_dict(info_user)                     #manda a actualizar al servicio
        updated_user_dto = UserService.update_user(user_id, update_dto)        

        #si en el servicio no se encontro el usuario, devuelve error
        if not updated_user_dto:
            return jsonify({"error": "Usuario no encontrado."}), 404

        return redirect(url_for('personnel.index'))
    
        #return jsonify({
        #    "message": "Usuario actualizado correctamente",
        #    "user": asdict(updated_user_dto)
        #}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@personnel_bp.route('/<int:user_id>/toggle-status', methods=['POST'])
@permission_required('gestionar_usuarios')
def toggle_status(user_id):

    try:
        user_dto = UserService.toggle_user_status(user_id)
        if not user_dto:            
            return jsonify({"error": "Usuario no encontrado."}), 404

        return redirect(url_for('personnel.index'))
        #return jsonify({
        #    "message": "Estado actualizado con éxito",
        #    "user": asdict(user_dto)
        #}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@personnel_bp.route('/<int:user_id>/delete', methods=['POST', 'DELETE'])
@permission_required('gestionar_usuarios')
def delete(user_id):
    resultado = UserService.delete_user(user_id)
    if not resultado:
        flash("Usuario no encontrado.", "danger")
        return redirect(url_for('personnel.index'))

    if resultado["status"] == "deleted":
        flash("Usuario eliminado definitivamente con éxito.", "success")
    else:
        flash("El usuario tiene registros asociados; se ha aplicado desactivación lógica.", "warning")
        
    return redirect(url_for('personnel.index'))