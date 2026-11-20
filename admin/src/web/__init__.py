from flask import Flask, redirect, url_for, session, render_template, request, jsonify
from flask_cors import CORS
from flask_session import Session
from src.web.handlers.error import error_400
from src.core.database import db, init_app as init_db
from src.web.config import config  
import os
import shutil

# Inicializar la extensión de FlaskSession
server_session = Session()

def _verificar_variables_requeridas(app):
    """Detiene el arranque si falta alguna variable de entorno obligatoria del entorno elegido.

    Mira el valor final de la configuración, que puede venir con el prefijo de Vault
    (AUTH_SECRET_KEY); si el nombre no es una clave de la config (DATABASE_URL), mira os.environ.
    """
    vault = app.config.get("REQUIRED_ENV_VAULT", {})
    faltantes = [
        f"{nombre} (o {vault[nombre]})" if nombre in vault else nombre
        for nombre in app.config.get("REQUIRED_ENV", ())
        if not str((app.config[nombre] if nombre in app.config else os.environ.get(nombre)) or "").strip()
    ]
    if faltantes:
        raise RuntimeError(
            "Faltan variables de entorno obligatorias: " + ", ".join(faltantes)
            + ". Completalas en admin/.env (local) o en Vault (producción) (ver admin/.env.example)."
        )

# esta función crea la app de Flask, carga la configuración según el entorno y registra los blueprints
def create_app(env_name='production', env=None, **kwargs):
    if env is not None:
        env_name = env

    app = Flask(__name__, static_folder=os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "..", "static")
    ),)
    
    # Cargar la configuración según el entorno
    if env_name not in config: 
        raise ValueError(
            f"Entorno '{env_name}' inválido. Opciones: {', '.join(config)}."
        )
    app.config.from_object(config[env_name])
    _verificar_variables_requeridas(app)

    CORS(app, resources={r"/api/.*": {"origins": app.config.get("CORS_ORIGINS", "*")}}, supports_credentials=True)

    # Limpiar los archivos de sesión al arrancar sin romper el enlace simbólico de Capistrano
    SESSION_DIR = os.path.join(os.getcwd(), 'flask_session')
    if os.path.exists(SESSION_DIR) and not os.path.islink(SESSION_DIR):
        shutil.rmtree(SESSION_DIR)
    elif os.path.exists(SESSION_DIR) and os.path.islink(SESSION_DIR):
        # Si es un symlink, borramos el contenido interno pero mantenemos el enlace
        for file in os.listdir(SESSION_DIR):
            file_path = os.path.join(SESSION_DIR, file)
            try:
                if os.path.isfile(file_path) or os.path.islink(file_path):
                    os.unlink(file_path)
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)
            except Exception as e:
                print(f"No se pudo limpiar el archivo de sesión {file_path}: {e}")
    
    # Inicializar FlaskSession y la base de datos (Única vez)
    server_session.init_app(app)
    init_db(app)

    from src.web.handlers.error import error_401, error_403, error_404, error_500
    app.register_error_handler(400, error_400)
    app.register_error_handler(401, error_401)
    app.register_error_handler(403, error_403)
    app.register_error_handler(404, error_404)
    app.register_error_handler(500, error_500)

    from src.web.handlers.csrf import init_csrf
    init_csrf(app)
    
    # Cargar modelos y crear las tablas automáticamente si no existen
    with app.app_context():
        from src.core.database import load_models, BaseModel
        load_models()
        
        # Importación explícita de modelos por seguridad dentro del contexto
        from src.core.modelos.users.user import Usuario
        from src.core.modelos.users.rol import Rol
        from src.core.modelos.users.permiso import Permiso
        from src.core.modelos.sectores.sector import Sector
        from src.core.modelos.pedidos.pedido import Pedido  
        from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
        from src.core.modelos.solicitudes.menu import Menu
        from src.core.modelos.solicitudes.tipoMenu import TipoMenu
        from src.core.modelos.entregas.entrega import Entrega
        from src.core.modelos.autorizaciones.autorizacion import Autorizacion
        from src.core.modelos.autorizaciones.historialAutorizacion import HistorialAutorizacion
        from src.core.modelos.cuotas.cuota import Cuota
        from src.core.modelos.personas.persona import Persona
        from src.core.modelos.personas.tipoPersona import TipoPersona
        from src.core.modelos.historiales.historialSector import HistorialSector
        from src.core.modelos.configuracion.configuration import SystemConfiguration 
        
        engine = db.engines["default"]
        BaseModel.metadata.create_all(engine)
        
    @app.route('/')
    def home():
        if 'user_id' not in session:
            return redirect(url_for('auth.login_form'))
        return render_template('home.html')

    from src.core.services.generalSettingsService import generalSettingsService

    @app.context_processor
    def inject_system_config():
        try:
            return dict(system_config=generalSettingsService.get_system_configuration())
        except Exception:
            return dict(system_config=None)

    # importacion y registro de todos los blueprints
    from src.web.controllers.authController import auth_bp
    app.register_blueprint(auth_bp)
    from src.web.controllers.userController import users_bp
    app.register_blueprint(users_bp)
    from src.web.controllers.personnelController import personnel_bp
    app.register_blueprint(personnel_bp)
    from src.web.controllers.authorizationController import authorizations_bp
    app.register_blueprint(authorizations_bp)
    from src.web.controllers.deliveryController import delivery_bp
    app.register_blueprint(delivery_bp)
    from src.web.controllers.authorizedMealsController import meals_bp
    app.register_blueprint(meals_bp)
    from src.web.controllers.requestController import requests_view_bp
    app.register_blueprint(requests_view_bp)
    from src.web.controllers.quotaController import quotas_view_bp
    app.register_blueprint(quotas_view_bp)
    from src.web.controllers.summaryController import summary_bp         
    app.register_blueprint(summary_bp)
    from src.web.controllers.sectorController import sector_bp           
    app.register_blueprint(sector_bp)
    from src.web.controllers.generalSettingsController import generalSettings_bp
    app.register_blueprint(generalSettings_bp)

    # Blueprints de la API
    from src.web.api.api_quotas import quotas_api_bp
    app.register_blueprint(quotas_api_bp)
    from src.web.api.api_requests import requests_api_bp
    app.register_blueprint(requests_api_bp)
    from src.web.api.auth import auth_api_bp
    app.register_blueprint(auth_api_bp)
    from src.web.api.api_authorizedMeals import meals_api_bp
    app.register_blueprint(meals_api_bp)
    from src.web.api.api_personnel import personnel_api_bp
    app.register_blueprint(personnel_api_bp)
    from src.web.api.api_delivery import delivery_api_bp
    app.register_blueprint(delivery_api_bp)
    from src.web.api.api_sectors import sector_api_bp
    app.register_blueprint(sector_api_bp)
    from src.web.api.api_summary import summary_api_bp
    app.register_blueprint(summary_api_bp)
    from src.web.api.api_authorizations import authorizations_api_bp
    app.register_blueprint(authorizations_api_bp)
    from src.web.api.api_general_settings import general_settings_api_bp
    app.register_blueprint(general_settings_api_bp)
    from src.web.api.api_health_routes import health_bp
    app.register_blueprint(health_bp)

    # Deshabilitar almacenamiento en caché para respuestas HTML
    @app.after_request
    def no_cache_html(response):
        if "text/html" in response.headers.get("Content-Type", ""):
            response.headers["Cache-Control"] = (
                "no-store, no-cache, must-revalidate, max-age=0"
            )
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response
    
    # Interceptor dinámico para el modo mantenimiento basado en la Base de Datos
    @app.before_request
    def check_maintenance_mode():
        if request.endpoint and request.endpoint.startswith('static'):
            return

        ruta = request.path.rstrip('/') or '/'

        # Permitir el acceso a mantenimiento para desactivarlo
        if ruta.startswith('/settings/maintenance'):
            return

        # Permitir login/logout/refresh de la app privada y de la API, más /api/configuration
        rutas_permitidas = {
            '/auth/login',
            '/auth/logout',
            '/api/auth/login',
            '/api/auth/google',
            '/api/auth/refresh',
            '/api/auth/logout',
            '/api/configuration',
            '/api/health',
        }
        if ruta in rutas_permitidas:
            return

        try:
            config_sys = generalSettingsService.get_system_configuration()
            if config_sys and config_sys.maintenance_mode:
                # Permitir que los administradores sigan navegando internamente
                if session.get('role') == 'Administrador':
                    return

                mensaje = config_sys.maintenance_message

                if request.path.startswith('/api/'):
                    return jsonify({"error": mensaje, "status": 503}), 503

                # Renderizar la plantilla de mantenimiento con el mensaje actual
                return render_template('mantenimiento.html', mensaje=mensaje), 503
        except Exception:
            pass

    return app