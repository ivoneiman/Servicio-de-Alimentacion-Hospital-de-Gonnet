from flask import Flask, redirect, url_for, session, render_template
from flask_session import Session
from src.core.database import db, init_app as init_db
from src.web.config import config  
import os
import shutil

# Inicializar la extensión de FlaskSession
server_session = Session()

def create_app(env_name='development'):
    app = Flask(__name__)
    
    # Cargar la configuración según el entorno
    app.config.from_object(config[env_name])

    #asi cada vez que se levante o baje el sistema, se cierre la sesion
    SESSION_DIR = os.path.join(os.getcwd(), 'flask_session')
    if os.path.exists(SESSION_DIR):
        shutil.rmtree(SESSION_DIR)
    
    # Inicializar FlaskSession y la base de datos
    server_session.init_app(app)
    init_db(app)
    
    with app.app_context():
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
        from src.core.modelos.cuotas.cuota import Cuota
        from src.core.modelos.personas.persona import Persona
        from src.core.modelos.personas.tipoPersona import TipoPersona
        
    @app.route('/')
    def home():
        if 'user_id' not in session:                            #si no esta logueado, redirige al formulario de login
            return redirect(url_for('auth.login_form'))
        return render_template('home.html')


    # importacion y registro de todos los blueprints
    from src.web.controllers.authController import auth_bp              #blueprint de logueo
    app.register_blueprint(auth_bp)
    from src.web.controllers.userController import personnel_bp         #blueprint de usuarios
    app.register_blueprint(personnel_bp)
    
    return app