from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from src.core.services.authService import AuthService

# Blueprint para autenticación 
auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/login', methods=['GET'])
def login_form():
    """Muestra el formulario de inicio de sesión."""
    # Si ya esta logueado, se redirige al inicio
    if 'user_id' in session:
        return redirect(url_for('home')) 
    return render_template('auth/login.html')

@auth_bp.route('/login', methods=['POST'])
def login():
    """Procesa las credenciales enviadas desde el formulario HTML."""
    email = request.form.get('email').strip()                      
    password = request.form.get('contrasena') or request.form.get('password')    #se pone password para que se evite posible fallo

    if not email or not password:
        flash("Se debe ingresar correo electrónico y contraseña.", "danger")
        return redirect(url_for('auth.login_form'))

    try:
        # Se llama al servicio para autenticar
        user = AuthService.authenticate(email, password)

        #se limpian los errores anteriores
        session.pop('_flashes', None)                           # es decir, por fallos de credenciales por ejemplo
        
        # Carga los datos en FlaskSession
        session_data = AuthService.get_session_data(user)
        for key, value in session_data.items():
            session[key] = value
        session.modified = True
        
        # muestra los datos de la sesion en la consola
        print("Datos guardados en session:", dict(session))
        return redirect(url_for('home')) 

    except ValueError as e:                                 #si da error se informa, y recarga el formulario de inicio de sesion
        flash(str(e), "danger")
        return redirect(url_for('auth.login_form'))

@auth_bp.route('/logout', methods=['GET', 'POST'])
def logout():
    """Cierra la sesión y redirige al login."""
    session.clear()                                             #se limpia la session
    flash("Sesión cerrada correctamente.", "info")
    return redirect(url_for('auth.login_form'))