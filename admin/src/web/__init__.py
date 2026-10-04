from flask import Flask
from flask import render_template
from .config import config
from src.web.handlers import error
from src.core import database

def create_app(env="development", static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)
    app.config.from_object(config[env])
    print(f"Configuración cargada: {env}")

    database.init_app(app)
    @app.route('/')
    def home():
        return render_template('home.html')

    app.register_error_handler(404, error.error_404)
    app.register_error_handler(401, error.error_401)
    app.register_error_handler(500, error.error_500)
    
    @app.cli.command('reset-db')
    def reset_db():
        database.reset_db()
        print("Se reinicio la base de datos")
    
    return app