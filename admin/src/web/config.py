import os #para leer desde las variables de entorno que necesitamos

# clase que define la configuración básica para que en producción funcione.
class Config:
	SECRET_KEY = os.environ.get('SECRET_KEY', 'mysecretkey')
	TESTING = False
	SESSION_TYPE = 'filesystem'
	SESSION_PERMANENT = False											# cada vez que se baje la app, se cierre la sesion
	SESSION_FILE_DIR = os.path.join(os.getcwd(), 'flask_session')
	
class DevelopmentConfig(Config):
	TESTING = True #O debug? ES TRUE PQ ESTOY EN MODO DESARROLLO
	DB_USER = os.environ.get('DB_USER', 'admin')
	DB_PASSWORD = os.environ.get('DB_PASSWORD', 'admin')
	DB_HOST = os.environ.get('DB_HOST', 'localhost')
	DB_PORT = os.environ.get('DB_PORT', '5432')
	DB_NAME = os.environ.get('DB_NAME', 'mydatabase')
	SQLALCHEMY_ENGINES = {
		'default': f'postgresql+psycopg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
	}
class ProductionConfig(Config):
	SQLALCHEMY_ENGINES = {
		'default': os.environ.get('DATABASE_URL')
	}
	
class TestingConfig(Config):
	TESTING = True
	
config = {
	'development': DevelopmentConfig,
	'production': ProductionConfig,
	'testing': TestingConfig,
}